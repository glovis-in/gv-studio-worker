# तैयार (बाहर बने) वीडियो स्टूडियो पैनल में ड्राफ़्ट के रूप में डालता है। पोस्ट सिर्फ़ पैनल से मंज़ूरी पर होती है।
import json, os, subprocess, sys, requests
PANEL = os.environ.get("PANEL_URL", "").rstrip("/"); KEY = os.environ.get("WORKER_KEY", "")
if not PANEL or not KEY: print("PANEL_URL / WORKER_KEY secrets नहीं मिले"); sys.exit(1)
D = sys.argv[1] if len(sys.argv) > 1 else "media"
items = json.load(open(os.path.join(D, "videos.json"), encoding="utf-8")); bad = 0
for v in items:
    try:
        vp = os.path.join(D, v["file"]) if v.get("file") else os.path.join("/tmp", v["key"] + ".mp4")
        if v.get("src") and not v.get("file"):
            r = requests.get(v["src"], timeout=300); r.raise_for_status(); open(vp, "wb").write(r.content)
        tp = os.path.join(D, v["thumb"]) if v.get("thumb") else os.path.join("/tmp", v["key"] + ".jpg")
        if not v.get("thumb"):
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "1.5", "-i", vp, "-frames:v", "1", "-vf", "scale=720:-2", "-q:v", "3", tp], check=True)
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nk=1:nw=1", vp], capture_output=True, text=True, check=True).stdout.strip())
        with open(vp, "rb") as fv, open(tp, "rb") as ft:
            r = requests.post(f"{PANEL}/api.php?a=import", headers={"X-Worker-Key": KEY}, timeout=600,
                              data={"product": v["product"], "title": v["title"], "caption": v["caption"], "lang": v.get("lang", "hi"), "duration": f"{dur:.1f}", "voice": 1},
                              files={"video": (v["key"] + ".mp4", fv, "video/mp4"), "thumb": (v["key"] + ".jpg", ft, "image/jpeg")})
        print(v["key"], f"{dur:.1f}s", r.status_code, r.text[:200])
        if r.status_code != 200: bad += 1
    except Exception as e:
        bad += 1; print(v["key"], "गड़बड़:", e)
sys.exit(1 if bad else 0)
