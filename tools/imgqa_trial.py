"""प्रयोग (sample/imgqa ब्रांच): पुराना बनाम नया चित्र-मॉडल, और मुफ़्त जाँच-मॉडल कितने सही पकड़ते हैं।"""
import base64, io, json, os, sys, time
import requests
from PIL import Image

A, T = os.environ["CF_ACCOUNT_ID"].strip(), os.environ["CF_API_TOKEN"].strip()
H = {"Authorization": "Bearer " + T}
BASE = f"https://api.cloudflare.com/client/v4/accounts/{A}/ai"
os.makedirs("out", exist_ok=True)
LOG = []

def log(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); LOG.append(s)

def models():
    for task in ("Text-to-Image", "Image-to-Text", "Text Generation"):
        try:
            r = requests.get(f"{BASE}/models/search", headers=H, params={"task": task, "per_page": 100}, timeout=60)
            names = [m.get("name") for m in r.json().get("result", [])]
            log("MODELS", task, json.dumps(names))
        except Exception as e:
            log("models err", task, e)

STY = {"3d": "stylised 3D animated feature film still, Pixar-like CGI, soft rounded shapes, expressive friendly characters, smooth materials, warm cinematic lighting, vibrant colours, Indian setting",
       "real": "photorealistic documentary photograph, natural light, true colours, 35mm lens, everyday Indian setting and ordinary Indian people"}
OLDNEG = "vertical composition with the subject in the centre. clean uncluttered background, any screens show only simple abstract shapes and colour blocks, ordinary unnamed people"
NEWRULE = ("Composition: at most two people, each fully inside the frame from head to toe or from the waist up, clearly separated, "
           "facing the camera with natural correct anatomy, one head, two arms, two hands with five fingers; "
           "all walls, boards, screens, clothes and signs are completely plain with no writing of any kind; vertical 9:16 frame")
PROMPTS = [
    ("students", "Three Indian college students walking together in front of a modern institute building with green lawns"),
    ("market", "A busy Indian vegetable market with shopkeepers and customers"),
    ("farmer", "An Indian farmer standing in a green field checking a weather app on his smartphone"),
    ("office", "Young office staff working at computers in a small Indian office"),
    ("class", "A teacher teaching children in a village school classroom with a blackboard"),
    ("panchayat", "Villagers gathered at a gram panchayat meeting under a large tree"),
]

def schnell(p, seed):
    r = requests.post(f"{BASE}/run/@cf/black-forest-labs/flux-1-schnell", headers=H, json={"prompt": p[:2000], "steps": 6}, timeout=180)
    j = r.json()
    if r.status_code != 200: raise RuntimeError(f"{r.status_code} {r.text[:300]}")
    return base64.b64decode(j["result"]["image"])

def klein(p, seed, model="flux-2-klein-4b", w=768, h=1344):
    files = {"prompt": (None, p[:2000]), "width": (None, str(w)), "height": (None, str(h)), "seed": (None, str(seed))}
    r = requests.post(f"{BASE}/run/@cf/black-forest-labs/{model}", headers=H, files=files, timeout=180)
    if r.status_code != 200: raise RuntimeError(f"{r.status_code} {r.text[:300]}")
    j = r.json(); res = j.get("result") or j
    return base64.b64decode(res["image"])

QA = """You are a strict quality inspector for AI-generated pictures that will be used in a professional news video.
Look very carefully at every person or character, one by one, and at the whole picture. Report:
- people: how many people/characters are visible
- anatomy_ok: false if ANY person has a missing head, a head hidden or cut off by something it should not be, a body without head, extra or missing arms/legs, limbs joined wrongly, merged or melted bodies, distorted or broken faces, or clearly wrong hands. Body parts cut only by the picture's outer edge are fine.
- text: "none" if there is no writing at all, "tiny" if only tiny unreadable marks, "visible" if any letters, words, numbers, signboards, logos or fake writing can be seen
- glitch: true if anything else looks clearly broken or nonsensical
- problems: a few words describing what is wrong, or ""
Reply ONLY with JSON like {"people":2,"anatomy_ok":true,"text":"none","glitch":false,"problems":""}"""

def small_b64(data):
    im = Image.open(io.BytesIO(data)).convert("RGB"); im.thumbnail((640, 640))
    b = io.BytesIO(); im.save(b, "JPEG", quality=88); return base64.b64encode(b.getvalue()).decode()

def ask_vision(model, data):
    b64 = small_b64(data)
    bodies = [
        {"messages": [{"role": "user", "content": [{"type": "text", "text": QA}, {"type": "image_url", "image_url": {"url": "data:image/jpeg;base64," + b64}}]}], "max_tokens": 300, "temperature": 0},
        {"messages": [{"role": "user", "content": QA}], "image": list(base64.b64decode(b64)), "max_tokens": 300},
    ]
    last = None
    for k, body in enumerate(bodies):
        t = time.time()
        r = requests.post(f"{BASE}/run/{model}", headers=H, json=body, timeout=180)
        if r.status_code == 200:
            res = r.json().get("result") or {}
            out = res.get("response")
            if out is None and res.get("choices"): out = res["choices"][0]["message"]["content"]
            return {"form": k, "sec": round(time.time() - t, 1), "raw": out if isinstance(out, str) else json.dumps(out), "usage": res.get("usage")}
        last = f"{r.status_code} {r.text[:200]}"
    return {"err": last}

VIS = ["@cf/mistralai/mistral-small-3.1-24b-instruct", "@cf/meta/llama-4-scout-17b-16e-instruct", "@cf/google/gemma-4-26b-a4b-it", "@cf/google/gemma-3-12b-it"]

def gemini(data):
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key: return {"err": "no key"}
    for m in ("gemini-2.5-flash", "gemini-2.0-flash"):
        r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent", headers={"x-goog-api-key": key},
                          json={"contents": [{"parts": [{"text": QA}, {"inline_data": {"mime_type": "image/jpeg", "data": small_b64(data)}}]}]}, timeout=120)
        if r.status_code == 200:
            return {"model": m, "raw": r.json()["candidates"][0]["content"]["parts"][0]["text"]}
        last = f"{m} {r.status_code} {r.text[:150]}"
    return {"err": last}

models()
results = []
mode = sys.argv[1] if len(sys.argv) > 1 else "full"
for name, p in PROMPTS:
    for look in ("3d", "real"):
        variants = [("old", lambda s: schnell(f"{p}. {STY[look]}. {OLDNEG}", s)),
                    ("klein", lambda s: klein(f"{p}. {STY[look]}. {NEWRULE}", s))]
        for vname, fn in variants:
            for seed in (11,):
                fn_ = f"out/{name}_{look}_{vname}_{seed}.jpg"
                try:
                    t = time.time(); data = fn(seed)
                    Image.open(io.BytesIO(data)).convert("RGB").save(fn_, "JPEG", quality=90)
                    gen_s = round(time.time() - t, 1)
                except Exception as e:
                    log("GENFAIL", fn_, str(e)[:300]); continue
                row = {"file": fn_, "gen_sec": gen_s, "checks": {}}
                for vm in VIS:
                    row["checks"][vm.split("/")[-1]] = ask_vision(vm, data)
                row["checks"]["gemini"] = gemini(data)
                log(json.dumps(row, ensure_ascii=False))
                results.append(row)
json.dump(results, open("out/results.json", "w"), ensure_ascii=False, indent=1)
open("out/log.txt", "w").write("\n".join(LOG))
