"""Global Vision Studio: चित्र/क्लिप वाले एक्सप्लेनर — 3D-लुक (product = "explainer_3d") और असली जैसा (product = "explainer_real")।

हर दृश्य की पंक्ति से एक पूरी-स्क्रीन (9:16) तस्वीर बनती है, उस पर धीमी हलचल (ज़ूम/पैन), ऊपर शीर्षक-कार्ड, नीचे बोले जा रहे
शब्दों के कैप्शन, और वही आवाज़ + संगीत जो फ्लैट 2D एक्सप्लेनर में है। सब मुफ़्त रास्तों से:

  दृश्य का अंग्रेज़ी विवरण (prompt): AI कुंजी (ANTHROPIC/GEMINI/GROQ) → Cloudflare Workers AI (मुफ़्त सीमा) → Pollinations (बिना कुंजी)
                                    → कुछ न मिले तो पंक्ति ही।
  तस्वीर: Cloudflare FLUX-1 schnell (CF_ACCOUNT_ID + CF_API_TOKEN, रोज़ 10,000 मुफ़्त neurons) → Pollinations (बिना कुंजी) → ब्रांड रंग।
  असली क्लिप (सिर्फ़ realistic): Pexels (PEXELS_API_KEY, मुफ़्त) से खड़ा वीडियो; न मिले तो असली जैसी तस्वीर।

Pexels की क्लिप लगे तो कैप्शन में "वीडियो: Pexels" जुड़ता है (उनकी शर्त)।
"""
import base64, json, os, re, subprocess, time
from urllib.parse import quote

import requests
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import flat2d

W, H, FPS = 1080, 1920, 30
FONTS = flat2d.FONTS
UA = {"User-Agent": "GlobalVisionStudio/1.0"}

STYLE = {
    "3d": ("stylised 3D animated feature film still, Pixar-like CGI, soft rounded shapes, expressive friendly characters, "
           "smooth materials, warm cinematic lighting, vibrant colours, Indian setting, vertical composition with the subject in the centre"),
    "real": ("photorealistic documentary photograph, natural light, true colours, shallow depth of field, 35mm lens, "
             "everyday Indian setting and ordinary Indian people, vertical composition with the subject in the centre"),
}
# FLUX schnell नकारात्मक शब्द नहीं समझता ("no flags" लिखने से झंडे आ जाते हैं), इसलिए सकारात्मक भाषा
NEG = "clean uncluttered background, any screens show only simple abstract shapes and colour blocks, ordinary unnamed people"

PROMPT_SYSTEM = """You turn the scene lines of a short Hindi explainer reel into image prompts.
For EVERY scene index write:
- "prompt": one English sentence (max 45 words) describing a single concrete picture that shows exactly what that line is about
  (the real objects, place, people and action), set in everyday India (towns, villages, offices, shops, schools of India).
  People must be ordinary, generic, respectfully shown. Describe only what is visible; do not mention signs, writing, flags or logos at all.
- "query": 2 to 4 plain English words to search a stock-video library for the same idea (e.g. "farmer using smartphone").
Different scenes must show different pictures. Return ONLY JSON: {"v":[{"i":0,"prompt":"...","query":"..."}, ...]}"""


# ------------------------------------------------------------------ दृश्य-विवरण (prompt)
def _cf_ok() -> bool:
    return bool(os.environ.get("CF_ACCOUNT_ID", "").strip() and os.environ.get("CF_API_TOKEN", "").strip())


def _cf_run(model: str, payload: dict, timeout=120) -> dict:
    acct, tok = os.environ["CF_ACCOUNT_ID"].strip(), os.environ["CF_API_TOKEN"].strip()
    r = requests.post(f"https://api.cloudflare.com/client/v4/accounts/{acct}/ai/run/{model}",
                      headers={"Authorization": "Bearer " + tok}, json=payload, timeout=timeout)
    if r.status_code != 200:
        raise RuntimeError(f"HTTP {r.status_code}: {r.text[:300]}")
    j = r.json()
    if not j.get("success", True):
        raise RuntimeError(str(j.get("errors"))[:200])
    return j.get("result") or {}


def _json_from(txt: str) -> dict:
    txt = re.sub(r"^```(?:json)?|```$", "", (txt or "").strip(), flags=re.M).strip()
    a, b = txt.find("{"), txt.rfind("}")
    return json.loads(txt[a:b + 1]) if 0 <= a < b else {}


def _ask_free(system: str, prompt: str, log=print) -> dict:
    """पहले मौजूदा AI कुंजियाँ, फिर Cloudflare (मुफ़्त सीमा), फिर Pollinations (बिना कुंजी)।"""
    import illustrate
    if illustrate.has_key():
        raw = illustrate._ask(system, prompt, log)
        if raw:
            return raw
    if _cf_ok():
        for m in ("@cf/meta/llama-3.3-70b-instruct-fp8-fast", "@cf/meta/llama-3.1-8b-instruct"):
            try:
                res = _cf_run(m, {"messages": [{"role": "system", "content": system}, {"role": "user", "content": prompt}], "max_tokens": 3000})
                raw = res.get("response")
                raw = raw if isinstance(raw, dict) else _json_from(str(raw))
                if raw:
                    log("दृश्य-विवरण: Cloudflare " + m.split("/")[-1])
                    return raw
            except Exception as e:
                log(f"दृश्य-विवरण: Cloudflare {m} विफल ({str(e)[:120]})")
    try:
        r = requests.post("https://text.pollinations.ai/openai", headers=UA, timeout=120, json={
            "model": "openai", "messages": [{"role": "system", "content": system}, {"role": "user", "content": prompt}],
            "response_format": {"type": "json_object"}})
        r.raise_for_status()
        raw = _json_from(r.json()["choices"][0]["message"]["content"])
        if raw:
            log("दृश्य-विवरण: Pollinations")
            return raw
    except Exception as e:
        log(f"दृश्य-विवरण: Pollinations विफल ({str(e)[:120]})")
    return {}


def visual_prompts(lines: list, topic: str, log=print) -> list:
    """lines: हर दृश्य की पंक्ति (हिंदी) → [{"prompt":..., "query":...} या {}, ...]"""
    out = [{} for _ in lines]
    todo = [(i, t) for i, t in enumerate(lines) if t]
    if not todo:
        return out
    raw = _ask_free(PROMPT_SYSTEM, f"Video topic (Hindi): {topic or '-'}\n\nScenes (index: line):\n" +
                    "\n".join(f"{i}: {t}" for i, t in todo), log)
    for it in (raw.get("v") or raw.get("scenes") or []):
        try:
            i = int(it.get("i"))
        except Exception:
            continue
        if 0 <= i < len(out) and str(it.get("prompt") or "").strip():
            out[i] = {"prompt": str(it["prompt"]).strip()[:400], "query": str(it.get("query") or "").strip()[:60]}
    return out


# ------------------------------------------------------------------ तस्वीर और क्लिप
def _save_img(data: bytes, out: str) -> bool:
    try:
        from io import BytesIO
        im = Image.open(BytesIO(data)).convert("RGB")
        if min(im.size) < 256:
            return False
        im.save(out, "JPEG", quality=94)
        return True
    except Exception:
        return False


_POLL_OFF = False


def gen_image(prompt: str, look: str, seed: int, out: str, log=print) -> str:
    """सफल हो तो स्रोत का नाम ("cloudflare"/"pollinations"), वरना ""।"""
    full = f"{prompt}. {STYLE[look]}. {NEG}"
    if _cf_ok():
        try:
            for payload in ({"prompt": full[:2000], "steps": 6}, {"prompt": full[:1500]}):
                try:
                    res = _cf_run("@cf/black-forest-labs/flux-1-schnell", payload)
                except RuntimeError as e:
                    log(f"तस्वीर: Cloudflare ({len(payload)} खाने) विफल: {str(e)[:300]}")
                    continue
                if res.get("image") and _save_img(base64.b64decode(res["image"]), out):
                    return "cloudflare"
        except Exception as e:
            log(f"तस्वीर: Cloudflare विफल ({str(e)[:200]})")
    global _POLL_OFF
    for attempt in range(0 if _POLL_OFF else 3):
        try:
            url = (f"https://image.pollinations.ai/prompt/{quote(full[:900])}"
                   f"?width=768&height=1344&nologo=true&private=true&model=flux&seed={seed}")
            r = requests.get(url, headers=UA, timeout=180)
            if r.status_code == 200 and _save_img(r.content, out):
                return "pollinations"
            log(f"तस्वीर: Pollinations HTTP {r.status_code}")
            if r.status_code in (401, 402, 403):   # बिना कुंजी की मुफ़्त सीमा ख़त्म — इस वीडियो में दोबारा न आज़माएँ
                _POLL_OFF = True
                break
        except Exception as e:
            log(f"तस्वीर: Pollinations विफल ({str(e)[:120]})")
        time.sleep(6 + attempt * 6)   # बिना कुंजी: लगभग 5 सेकंड में एक अनुरोध
    return ""


def pexels_clip(query: str, need: float, used: set, out: str, log=print) -> bool:
    key = os.environ.get("PEXELS_API_KEY", "").strip()
    if not key or not query:
        return False
    try:
        r = requests.get("https://api.pexels.com/videos/search", headers={"Authorization": key, **UA}, timeout=60,
                         params={"query": query, "orientation": "portrait", "size": "medium", "per_page": 10})
        r.raise_for_status()
        for v in r.json().get("videos", []):
            if v.get("id") in used or float(v.get("duration") or 0) < min(need, 4):
                continue
            files = [f for f in v.get("video_files", []) if f.get("height") and f.get("width") and f["height"] > f["width"]
                     and f.get("file_type") == "video/mp4" and f["height"] >= 1280]
            if not files:
                continue
            f = min(files, key=lambda f: abs(f["height"] - 1920))
            with requests.get(f["link"], headers=UA, timeout=180, stream=True) as d:
                d.raise_for_status()
                with open(out, "wb") as fh:
                    for chunk in d.iter_content(1 << 16):
                        fh.write(chunk)
            used.add(v.get("id"))
            return True
    except Exception as e:
        log(f"क्लिप: Pexels विफल ({str(e)[:120]})")
    return False


# ------------------------------------------------------------------ अक्षर (हिंदी + अंग्रेज़ी मिलाकर)
_FCACHE = {}


def _font(size: int, weight: int, script: str):
    name = f"mukta-{'devanagari' if script == 'dev' else 'latin'}-{weight}-normal.woff2"
    k = (name, size)
    if k not in _FCACHE:
        _FCACHE[k] = ImageFont.truetype(os.path.join(FONTS, name), size, layout_engine=ImageFont.Layout.RAQM)
    return _FCACHE[k]


def _runs(text: str):
    """देवनागरी और बाकी अक्षरों के टुकड़े (Mukta के दोनों फ़ॉन्ट अलग हैं)।"""
    out = []
    for ch in text:
        dev = "\u0900" <= ch <= "\u097F" or ch in "\u200c\u200d" or (ch == " " and out and out[-1][0] == "dev")
        s = "dev" if dev else "lat"
        if out and out[-1][0] == s:
            out[-1][1] += ch
        else:
            out.append([s, ch])
    return out


def text_w(text: str, size: int, weight: int) -> int:
    return int(sum(_font(size, weight, s).getlength(t) for s, t in _runs(text)))


def draw_text(d: ImageDraw.ImageDraw, x: float, y: float, text: str, size: int, weight: int, fill, anchor_center=False):
    if anchor_center:
        x -= text_w(text, size, weight) / 2
    for s, t in _runs(text):
        f = _font(size, weight, s)
        d.text((x, y), t, font=f, fill=fill)
        x += f.getlength(t)


def wrap(text: str, size: int, weight: int, maxw: int, maxlines: int = 3) -> list:
    words, lines, cur = (text or "").split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if text_w(t, size, weight) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    if len(lines) > maxlines:
        lines = lines[:maxlines]
        lines[-1] = lines[-1].rstrip(" ,.।") + "…"
    return lines


def _hex(c: str, a: int = 255):
    c = c.lstrip("#")
    return (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16), a)


# ------------------------------------------------------------------ परतें
def overlay(brand: dict, sc: dict, logo: Image.Image) -> Image.Image:
    """एक दृश्य की स्थिर परत: ऊपर ब्रांड-पट्टी, शीर्षक-कार्ड, नीचे गहरी छाया।"""
    o = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(o)
    # ऊपर हल्की छाया + ब्रांड
    for y in range(0, 260):
        d.line([(0, y), (W, y)], fill=(0, 0, 0, int(120 * (1 - y / 260))))
    x = 48
    if logo:
        lg = logo.copy()
        lg.thumbnail((88, 88))
        o.alpha_composite(lg, (x, 46))
        x += lg.width + 20
    draw_text(d, x, 56, brand["name"], 40, 800, (255, 255, 255, 255))
    draw_text(d, x, 104, brand.get("tag", ""), 26, 400, (255, 255, 255, 220))
    # नीचे कैप्शन के लिए छाया
    for y in range(1240, H):
        d.line([(0, y), (W, y)], fill=(0, 0, 0, int(205 * min(1, (y - 1240) / 420))))
    draw_text(d, W / 2, H - 78, brand.get("site", ""), 30, 700, (255, 255, 255, 200), anchor_center=True)
    if brand.get("ai_tag"):   # असली जैसे AI चित्र को असली फ़ोटो न समझा जाए
        tw = text_w(brand["ai_tag"], 26, 700)
        d.rounded_rectangle([W - tw - 76, 50, W - 40, 96], radius=20, fill=(0, 0, 0, 150))
        draw_text(d, W - tw - 58, 54, brand["ai_tag"], 26, 700, (255, 255, 255, 235))
    return o


def headline_card(brand: dict, sc: dict) -> Image.Image:
    """शीर्षक-कार्ड (अलग परत, ताकि अंदर आते हुए हिल सके)।"""
    kind = sc.get("kind")
    big = kind == "title"
    size = 76 if big else 62
    lines = wrap(sc.get("headline", ""), size, 800, W - 200, 3)
    subs = []
    for b in (sc.get("bullets") or [])[:1]:
        subs = wrap(b, 38, 700, W - 200, 2)
    num = sc.get("num")
    hh = 56 + len(lines) * int(size * 1.32) + (16 + len(subs) * 52 if subs else 0) + 40
    card = Image.new("RGBA", (W - 96, hh), (0, 0, 0, 0))
    d = ImageDraw.Draw(card)
    d.rounded_rectangle([0, 0, card.width - 1, hh - 1], radius=36, fill=(255, 255, 255, 236))
    d.rounded_rectangle([0, 0, 18, hh - 1], radius=9, fill=_hex(brand["accent"]))
    y = 46
    if kind == "myth":
        draw_text(d, 52, 14, "मिथक", 28, 800, _hex(brand["c2"]))
    if num:
        draw_text(d, 52, 10, f"{num}.", 32, 800, _hex(brand["accent"]))
    for ln in lines:
        draw_text(d, 52, y, ln, size, 800, _hex(brand["title"]))
        y += int(size * 1.32)
    if subs:
        y += 16
        for ln in subs:
            draw_text(d, 52, y, ln, 38, 700, _hex(brand["sub"]))
            y += 52
    return card


def caption_img(text: str) -> Image.Image:
    lines = wrap(text, 54, 800, W - 140, 2)
    im = Image.new("RGBA", (W, 170), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    y = 10 if len(lines) == 2 else 48
    for ln in lines:
        for dx, dy in ((3, 3), (0, 3), (3, 0)):
            draw_text(d, W / 2 + dx, y + dy, ln, 54, 800, (0, 0, 0, 170), anchor_center=True)
        draw_text(d, W / 2, y, ln, 54, 800, (255, 255, 255, 255), anchor_center=True)
        y += 74
    return im


def end_card(brand: dict, bg: Image.Image, logo: Image.Image) -> Image.Image:
    base = (bg.resize((W, H)).filter(ImageFilter.GaussianBlur(28)) if bg else Image.new("RGB", (W, H), brand["endbg"])).convert("RGBA")
    base.alpha_composite(Image.new("RGBA", (W, H), _hex(brand["endbg"], 215)))
    d = ImageDraw.Draw(base)
    y = 560
    if logo:
        lg = logo.copy()
        lg.thumbnail((300, 300))
        base.alpha_composite(lg, ((W - lg.width) // 2, y))
        y += lg.height + 50
    draw_text(d, W / 2, y, brand["full"], 72, 800, (255, 255, 255, 255), anchor_center=True); y += 110
    draw_text(d, W / 2, y, brand.get("line", ""), 40, 700, _hex(brand["accent"]), anchor_center=True); y += 90
    draw_text(d, W / 2, y, brand.get("endline", ""), 34, 400, (255, 255, 255, 230), anchor_center=True); y += 140
    draw_text(d, W / 2, y, brand.get("site", ""), 50, 800, (255, 255, 255, 255), anchor_center=True); y += 80
    draw_text(d, W / 2, y, brand.get("follow", ""), 34, 400, (255, 255, 255, 220), anchor_center=True)
    return base


def _cover_fit(im: Image.Image, w: int, h: int) -> Image.Image:
    s = max(w / im.width, h / im.height)
    im = im.resize((max(w, int(im.width * s + .5)), max(h, int(im.height * s + .5))), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))


# ------------------------------------------------------------------ एक दृश्य रेंडर
def _clip_frames(path: str, dur: float):
    """क्लिप को W×H, 30fps पर कच्चे फ़्रेम में (छोटी हो तो दोहराकर)।"""
    p = subprocess.Popen(["ffmpeg", "-hide_banner", "-loglevel", "error", "-stream_loop", "-1", "-i", path, "-t", f"{dur:.3f}",
                          "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS}",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    n = W * H * 3
    while True:
        b = p.stdout.read(n)
        if len(b) < n:
            break
        yield Image.frombuffer("RGB", (W, H), b, "raw", "RGB", 0, 1)
    p.wait()


def render_scene(brand, sc, i, lead, dur, out, bg_img=None, clip=None, logo=None, still_at=None):
    n = max(1, int(round(dur * FPS)))
    caps = [(t, caption_img(" ".join(ln))) for t, ln in flat2d.caption_pages(sc.get("narration") or "", lead, dur)]
    is_end = sc.get("kind") == "outro"
    if is_end:
        endimg = end_card(brand, bg_img, logo)
        ov, card = None, None
    else:
        ov, card = overlay(brand, sc, logo), headline_card(brand, sc)
        card_y = 220 if sc.get("kind") != "title" else 300
        if bg_img is not None:
            base = _cover_fit(bg_img, int(W * 1.18), int(H * 1.18))
        else:
            base = Image.new("RGB", (int(W * 1.18), int(H * 1.18)), brand["bar"])
    zin = (i % 2 == 0)
    pan = [(-1, 0), (1, 0), (0, -1), (0, 1)][i % 4]
    frames = _clip_frames(clip, dur) if clip else None

    def frame(k):
        t = k / FPS
        if is_end:
            z = 1.0 + 0.04 * (t / max(dur, .1))
            f = endimg.resize((int(W * z), int(H * z)), Image.BILINEAR)
            x, y = (f.width - W) // 2, (f.height - H) // 2
            return f.crop((x, y, x + W, y + H)).convert("RGB")
        p = min(1.0, t / max(dur, .1))
        if frames is not None:
            fr = next(frames, None)
            img = (fr if fr is not None else base.resize((W, H))).convert("RGBA")
        else:
            z = (1.0 + 0.14 * p) if zin else (1.14 - 0.14 * p)
            cw, ch = W * 1.18 / z, H * 1.18 / z
            mx, my = (W * 1.18 - cw) / 2, (H * 1.18 - ch) / 2
            cx = mx + pan[0] * mx * 0.6 * (p - .5)
            cy = my + pan[1] * my * 0.6 * (p - .5)
            img = base.transform((W, H), Image.EXTENT, (cx, cy, cx + cw, cy + ch), Image.BILINEAR).convert("RGBA")
        img.alpha_composite(ov)
        a = min(1.0, max(0.0, (t - 0.15) / 0.45))
        if a > 0:
            c = card if a >= 1 else Image.blend(Image.new("RGBA", card.size, (0, 0, 0, 0)), card, a)
            img.alpha_composite(c, (48, int(card_y + 40 * (1 - a) ** 2)))
        cur = None
        for st, ci in caps:
            if t >= st:
                cur = ci
        if cur is not None:
            img.alpha_composite(cur, (0, 1560))
        return img.convert("RGB")

    if still_at is not None:
        if frames is not None:
            for _ in range(int(still_at * FPS)):
                next(frames, None)
        frame(int(still_at * FPS)).save(out, "JPEG", quality=92)
        return
    tmp = out[:-4] + ".tmp.mp4"
    pr = subprocess.Popen(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "19", "-preset", "veryfast",
                           "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    try:
        for k in range(n):
            pr.stdin.write(frame(k).tobytes())
        pr.stdin.close()
        if pr.wait() != 0:
            raise RuntimeError("ffmpeg विफल (scenic दृश्य)")
    except BrokenPipeError:
        raise RuntimeError("ffmpeg बीच में बंद हुआ (scenic दृश्य)")
    os.replace(tmp, out)


# ------------------------------------------------------------------ पूरी वीडियो
def build_scenic(spec: dict, look: str, lang: str, workdir: str, voice: bool, voice_kind: str, tts, dur_of, music, log=print) -> dict:
    """look = "3d" या "real"। नतीजा build.build_video जैसा: video, thumb, duration, voice, caption, title।"""
    os.makedirs(workdir, exist_ok=True)
    brand = dict(flat2d.BRANDS["glovis"], key="glovis")
    if look == "real":
        brand["ai_tag"] = "AI चित्र" if lang == "hi" else "AI image"
    lp = os.path.join(flat2d.ASSETS, brand["logo"])
    logo = Image.open(lp).convert("RGBA") if os.path.exists(lp) else None
    scenes = spec["scenes"]
    lines = ["" if sc["kind"] == "outro" else " — ".join(x for x in [sc.get("headline"), " ; ".join(sc.get("bullets") or []), sc.get("narration")] if x)
             for sc in scenes]
    vis = visual_prompts(lines, spec.get("product", ""), log)
    # आवाज़ पहले, ताकि हर दृश्य की लंबाई पता हो
    auds, durs, vok = [], [], False
    for i, sc in enumerate(scenes):
        d, a = (4.0 if sc["kind"] == "outro" else 3.6), None
        if voice and sc.get("narration"):
            a = tts(sc["narration"], lang, os.path.join(workdir, f"v{i}.mp3"), voice_kind)
            if a:
                d, vok = max(d, dur_of(a) + 0.9), True
        durs.append(d)
        auds.append(a)
    # तस्वीरें / क्लिप
    bgs, clips, used, src = [], [], set(), {}
    last = None
    for i, sc in enumerate(scenes):
        img, clip = None, None
        if sc["kind"] != "outro":
            v = vis[i] or {}
            prompt = v.get("prompt") or lines[i]
            if look == "real":
                cp = os.path.join(workdir, f"c{i}.mp4")
                if pexels_clip(v.get("query") or "", durs[i], used, cp, log):
                    clip = cp
                    src["pexels"] = src.get("pexels", 0) + 1
            ip = os.path.join(workdir, f"b{i}.jpg")
            if clip is None or i == 0:
                s = gen_image(prompt, look, 1000 + i * 37, ip, log)
                if s:
                    img = Image.open(ip).convert("RGB")
                    src[s] = src.get(s, 0) + 1
            if img is not None:
                last = img
        bgs.append(img if sc["kind"] != "outro" else last)
        clips.append(clip)
    log("स्रोत: " + (", ".join(f"{k} {v}" for k, v in src.items()) or "कोई तस्वीर नहीं — ब्रांड रंग"))
    files = []
    for i, sc in enumerate(scenes):
        f = os.path.join(workdir, f"s{i}.mp4")
        log(f"दृश्य {i + 1}/{len(scenes)} ({sc['kind']}, {durs[i]:.1f}s)")
        render_scene(brand, sc, i, 0.5 if auds[i] else 0.2, durs[i], f, bgs[i], clips[i], logo)
        files.append(f)
    cover = os.path.join(workdir, "cover.jpg")
    render_scene(brand, scenes[0], 0, 0.5, durs[0], cover, bgs[0], clips[0], logo, still_at=min(1.6, durs[0] - 0.2))
    lst = os.path.join(workdir, "list.txt")
    with open(lst, "w") as fh:
        fh.write("".join(f"file '{os.path.abspath(x)}'\n" for x in files))
    silent = os.path.join(workdir, "silent.mp4")
    flat2d._ff("-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", silent)
    total = float(sum(durs))
    mus = music(total, os.path.join(workdir, "music.wav"))
    inputs = ["-i", silent, "-i", mus]
    mix = ["[1:a]volume=" + ("0.18" if vok else "0.5") + "[m]"]
    labels, k, start = ["[m]"], 2, 0.0
    for i, a in enumerate(auds):
        if a:
            inputs += ["-i", a]
            ms = int((start + 0.5) * 1000)
            mix.append(f"[{k}:a]adelay={ms}|{ms},volume=1.6[a{i}]")
            labels.append(f"[a{i}]")
            k += 1
        start += durs[i]
    graph = ";".join(mix) + ";" + "".join(labels) + f"amix=inputs={len(labels)}:duration=first:normalize=0,alimiter=limit=0.95[aout]"
    out = os.path.join(workdir, "final.mp4")
    flat2d._ff(*inputs, "-filter_complex", graph, "-map", "0:v", "-map", "[aout]", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
               "-shortest", "-movflags", "+faststart", out + ".part.mp4")
    os.replace(out + ".part.mp4", out)
    cap = spec.get("caption", "")
    if src.get("pexels"):
        cap = (cap + "\n" if cap else "") + ("वीडियो: Pexels" if lang == "hi" else "Videos: Pexels")
    return {"video": out, "thumb": cover, "duration": total, "voice": vok, "caption": cap, "title": spec.get("product", ""),
            "sources": src}
