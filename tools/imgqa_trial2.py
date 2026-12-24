"""प्रयोग 2: जाँच-मॉडल जान-बूझकर खराब किए चित्र पकड़ते हैं या नहीं; klein के कुछ और बीज।"""
import base64, glob, io, json, os, time
import requests
from PIL import Image

A, T = os.environ["CF_ACCOUNT_ID"].strip(), os.environ["CF_API_TOKEN"].strip()
H = {"Authorization": "Bearer " + T}
BASE = f"https://api.cloudflare.com/client/v4/accounts/{A}/ai"
os.makedirs("out", exist_ok=True)
LOG = []
def log(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); LOG.append(s)

QA = """You are a strict quality inspector for AI-generated pictures used in a professional news video.
First, list EVERY person or character you can see (also small ones in the background), one by one. For each person say:
"head": "ok" if one complete head with a face (or back of the head) sits on the neck; "missing" if the body has no head or the head is replaced by background; "cut" if the head is cut off only by the picture edge; "deformed" if the head or face is broken, melted, doubled or monstrous.
"body": "ok", or "wrong" if arms/legs are missing, extra, fused, bent impossibly, or the body merges into another person or object.
Then report whether any writing is visible: "none", "tiny" (only tiny unreadable marks) or "visible" (letters, words, numbers, signboards, logos, fake writing).
Reply ONLY with JSON: {"persons":[{"where":"left","head":"ok","body":"ok"}],"text":"none","other_glitch":false,"problems":""}"""

def b64small(data, side=768):
    im = Image.open(io.BytesIO(data)).convert("RGB"); im.thumbnail((side, side))
    b = io.BytesIO(); im.save(b, "JPEG", quality=88); return base64.b64encode(b.getvalue()).decode()

def vision(model, data, max_tokens=600):
    body = {"messages": [{"role": "user", "content": [{"type": "text", "text": QA}, {"type": "image_url", "image_url": {"url": "data:image/jpeg;base64," + b64small(data)}}]}],
            "max_tokens": max_tokens, "temperature": 0}
    t = time.time()
    r = requests.post(f"{BASE}/run/{model}", headers=H, json=body, timeout=180)
    if r.status_code != 200:
        return {"err": f"{r.status_code} {r.text[:200]}"}
    res = r.json().get("result") or {}
    out = res.get("response")
    if out is None and res.get("choices"):
        m = res["choices"][0].get("message") or {}
        out = m.get("content") or ("REASONING:" + str(m.get("reasoning_content") or m.get("reasoning"))[:300])
    return {"sec": round(time.time() - t, 1), "raw": out if isinstance(out, str) else json.dumps(out), "neurons": (res.get("usage") or {}).get("neurons"),
            "keys": list(res.keys())[:8]}

def moondream(data):
    for body in ({"image": b64small(data), "prompt": QA}, {"image": list(base64.b64decode(b64small(data))), "prompt": QA}):
        r = requests.post(f"{BASE}/run/@cf/moondream/moondream3.1-9B-A2B", headers=H, json=body, timeout=180)
        if r.status_code == 200:
            return {"raw": json.dumps(r.json().get("result"))[:600]}
        last = f"{r.status_code} {r.text[:200]}"
    return {"err": last}

def klein(p, seed):
    files = {"prompt": (None, p[:2000]), "width": (None, "768"), "height": (None, "1344"), "seed": (None, str(seed))}
    r = requests.post(f"{BASE}/run/@cf/black-forest-labs/flux-2-klein-4b", headers=H, files=files, timeout=180)
    if r.status_code != 200: raise RuntimeError(f"{r.status_code} {r.text[:300]}")
    j = r.json(); return base64.b64decode((j.get("result") or j)["image"])

STY = {"3d": "stylised 3D animated feature film still, high quality CGI, soft rounded shapes, friendly Indian characters with warm brown skin in everyday Indian clothes, smooth materials, warm cinematic lighting, vibrant colours",
       "real": "photorealistic documentary photograph, natural light, true colours, 35mm lens, ordinary Indian people in everyday Indian clothes"}
RULE = ("Composition: one or two main people only, each fully inside the frame from head to toe or from the waist up, clearly separated, "
        "natural correct anatomy with one head, two arms and two hands; any background people are few, small and far away; "
        "all walls, boards, screens, clothes and signs are completely plain with no writing of any kind; vertical 9:16 frame")
GEN = [("students", "Three Indian college students walking together in front of a modern institute building with green lawns"),
       ("crowd", "Villagers gathered at a gram panchayat meeting under a large tree")]
VIS = ["@cf/mistralai/mistral-small-3.1-24b-instruct", "@cf/meta/llama-4-scout-17b-16e-instruct", "@cf/google/gemma-4-26b-a4b-it", "@cf/qwen/qwen3.8-27b"]

rows = []
inputs = sorted(glob.glob("tools/qa_inputs/*.jpg"))
for f in inputs:
    data = open(f, "rb").read()
    row = {"file": f, "checks": {}}
    for vm in VIS:
        row["checks"][vm.split("/")[-1]] = vision(vm, data, 1500 if ("gemma" in vm or "qwen" in vm) else 600)
    row["checks"]["moondream"] = moondream(data)
    log(json.dumps(row, ensure_ascii=False)); rows.append(row)
for name, p in GEN:
    for look in ("3d", "real"):
        for seed in (21, 37):
            fn = f"out/{name}_{look}_{seed}.jpg"
            try:
                data = klein(f"{p}. {STY[look]}. {RULE}", seed)
                Image.open(io.BytesIO(data)).convert("RGB").save(fn, "JPEG", quality=90)
            except Exception as e:
                log("GENFAIL", fn, e); continue
            row = {"file": fn, "checks": {k.split("/")[-1]: vision(k, data) for k in VIS[:2]}}
            log(json.dumps(row, ensure_ascii=False)); rows.append(row)
json.dump(rows, open("out/results2.json", "w"), ensure_ascii=False, indent=1)
open("out/log2.txt", "w").write("\n".join(LOG))
