"""शासकीय योजना वीडियो — टेम्पलेट newsbot-videos (सार्वजनिक) से लिया जाता है, ताकि तीनों पैनल एक ही रूप रखें।"""
import json, os, subprocess, sys

REPO = "https://github.com/shubhaanshujha-lab/newsbot-videos"


def build(spec: dict, wd: str, voice_kind: str = "f") -> dict:
    os.makedirs(wd, exist_ok=True)
    src = os.path.join(wd, "tpl")
    if not os.path.isdir(src):
        subprocess.run(["git", "clone", "-q", "--depth", "1", REPO, src], check=True, timeout=300)
    spec = dict(spec, voice="male" if voice_kind == "m" else "female")
    sp, out, th = (os.path.join(wd, n) for n in ("spec.json", "v.mp4", "t.jpg"))
    with open(sp, "w", encoding="utf-8") as f:
        json.dump(spec, f, ensure_ascii=False)
    r = subprocess.run([sys.executable, os.path.join(src, "scheme_video.py"), sp, out], cwd=src,
                       capture_output=True, text=True, timeout=900)
    print(r.stdout[-3000:])
    if r.returncode:
        raise RuntimeError((r.stderr or r.stdout)[-300:])
    if "बिना आवाज़" in r.stdout:
        raise RuntimeError("आवाज़ नहीं बन पाई, थोड़ी देर बाद दोबारा कोशिश करें")
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", out]))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "1.5", "-i", out, "-frames:v", "1", th], check=True)
    return {"video": out, "thumb": th, "title": spec["name"], "duration": dur, "voice": True,
            "caption": f'{spec["name"]}\n{spec["source"]}\n#सरकारीयोजना'}
