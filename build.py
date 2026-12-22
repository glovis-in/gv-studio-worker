"""वीडियो असेंबली: दृश्य + आवाज़ (edge-tts) + जनरेटेड संगीत → MP4 + कवर।"""
import asyncio, json, os, subprocess, wave, math
import numpy as np
import engine as E
import presets as PR

VOICES = {"hi": "hi-IN-SwaraNeural", "en": "en-IN-NeerjaNeural"}
VOICES_M = {"hi": "hi-IN-MadhurNeural", "en": "en-IN-PrabhatNeural"}


def dur_of(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path], capture_output=True, text=True)
    return float(r.stdout.strip() or 0)


GOOGLE_VOICES = {"f": "Aoede", "m": "Enceladus"}   # Chirp3-HD: VBFC और NewsBot वाली प्राकृतिक आवाज़ें


def tts_google(text, lang, out, voice_kind="f"):
    """Google Cloud TTS (Chirp3-HD Aoede/Enceladus)। कुंजी: secret GOOGLE_TTS_KEY। सफल हो तो wav पथ, वरना None।"""
    key = os.environ.get("GOOGLE_TTS_KEY", "").strip()
    if not key or not (text or "").strip():
        return None
    import base64, requests
    code = "hi-IN" if lang == "hi" else "en-IN"
    name = f"{code}-Chirp3-HD-{GOOGLE_VOICES.get(voice_kind, 'Aoede')}"
    try:
        r = requests.post("https://texttospeech.googleapis.com/v1/text:synthesize", params={"key": key}, timeout=90, json={
            "input": {"text": text}, "voice": {"languageCode": code, "name": name},
            "audioConfig": {"audioEncoding": "LINEAR16", "sampleRateHertz": 24000, "speakingRate": float(os.environ.get("TTS_RATE") or 0.96)}})
        if r.status_code != 200:
            print(f"Google TTS ({name}) HTTP {r.status_code}: {r.text[:200]}"); return None
        audio = base64.b64decode(r.json().get("audioContent", ""))
        if len(audio) < 1000:
            return None
        wav = os.path.splitext(out)[0] + ".wav"
        with open(wav, "wb") as f:
            f.write(audio)
        return wav
    except Exception as e:
        print("Google TTS विफल:", e); return None


def tts(text, lang, out, voice_kind="f", rate="+0%"):
    """सफल हो तो आवाज़ फ़ाइल का पथ, वरना None (तब वीडियो बिना आवाज़ के, सिर्फ़ संगीत के साथ बनता है)।
    पहले Google की Aoede (महिला) / Enceladus (पुरुष), कुंजी न हो या न चले तो मुफ़्त edge-tts (Swara/Madhur)।"""
    g = tts_google(text, lang, out, voice_kind)
    if g:
        return g
    try:
        import edge_tts
        v = (VOICES_M if voice_kind == "m" else VOICES)[lang]

        async def go():
            await edge_tts.Communicate(text, v, rate=rate).save(out)
        asyncio.run(go())
        return out if os.path.exists(out) and os.path.getsize(out) > 1000 else None
    except Exception as e:
        print("TTS विफल:", e); return None


def music(seconds, out_wav, seed=7):
    """नरम पैड + हल्की धुन, पूरी तरह जनरेट (कोई कॉपीराइट नहीं)।"""
    sr = 44100; n = int(seconds * sr); t = np.arange(n) / sr; rng = np.random.default_rng(seed)
    chords = [(220.0, 277.18, 329.63), (174.61, 220.0, 261.63), (196.0, 246.94, 293.66), (164.81, 207.65, 246.94)]
    bar = 4.0; y = np.zeros(n)
    for i in range(int(seconds / bar) + 1):
        a, b = int(i * bar * sr), min(n, int((i + 1) * bar * sr))
        if a >= n:
            break
        tt = t[a:b] - t[a]; env = np.minimum(1, tt / 0.8) * np.minimum(1, (bar - tt) / 0.8)
        for f in chords[i % 4]:
            y[a:b] += env * (np.sin(2 * np.pi * f * tt) + .3 * np.sin(2 * np.pi * 2 * f * tt)) * .18
    scale = [440, 493.88, 554.37, 659.25, 739.99, 880]
    for k in range(int(seconds / 0.5)):
        if rng.random() < .55:
            a = int(k * .5 * sr); L = int(.45 * sr); f = scale[rng.integers(len(scale))]
            tt = np.arange(min(L, n - a)) / sr
            y[a:a + len(tt)] += np.exp(-tt * 6) * np.sin(2 * np.pi * f * tt) * .07
    y /= max(1e-6, np.abs(y).max()); y *= .5
    fade = int(1.5 * sr); y[:fade] *= np.linspace(0, 1, fade); y[-fade:] *= np.linspace(1, 0, fade)
    with wave.open(out_wav, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((y * 32767).astype(np.int16).tobytes())
    return out_wav


def resolve(spec_or_key, lang):
    """key (प्रीसेट) या पूरा dict स्पेक स्वीकार करता है।"""
    if isinstance(spec_or_key, str):
        p = PR.PRODUCTS[spec_or_key]
        return {"product": p["name"][lang], "hook": p["hook"][lang], "tag": p["tag"][lang], "scenes": p["scenes"][lang], "caption": p["caption"][lang]}
    s = dict(spec_or_key); return s


def build_video(spec, lang, workdir, voice=True, voice_kind="f", log=print):
    os.makedirs(workdir, exist_ok=True)
    sp = resolve(spec, lang)
    brand = dict(PR.BRAND); brand["tagline"] = brand["tagline_hi"] if lang == "hi" else brand["tagline_en"]
    brand["phone_label"] = "संपर्क: " if lang == "hi" else "Call: "
    if sp.get("brand"):
        brand.update(sp["brand"])
    cx = E.Ctx(brand, lang)
    scenes, voices_ok = sp["scenes"], False
    files, durs, auds = [], [], []
    for i, s in enumerate(scenes):
        D = E.MIN_DUR.get(s["type"], 6.0); a = None
        if voice and s.get("say"):
            a = tts(s["say"], lang, os.path.join(workdir, f"v{i}.mp3"), voice_kind)
            if a:
                D = max(D, dur_of(a) + 1.0); voices_ok = True
        durs.append(D); auds.append(a)
    # सीन रेंडर
    for i, s in enumerate(scenes):
        f = os.path.join(workdir, f"s{i}.mp4"); log(f"दृश्य {i + 1}/{len(scenes)} ({s['type']}, {durs[i]:.1f}s)")
        E.render_scene(cx, s, durs[i], f); files.append(f)
    lst = os.path.join(workdir, "list.txt"); open(lst, "w").write("".join(f"file '{os.path.abspath(f)}'\n" for f in files))
    silent = os.path.join(workdir, "silent.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", silent], check=True)
    total = sum(durs)
    # आवाज़ ट्रैक: हर दृश्य की शुरुआत से 0.5s बाद
    mus = music(total, os.path.join(workdir, "music.wav"))
    out = os.path.join(workdir, "final.mp4"); tmp = out + ".part.mp4"
    inputs = ["-i", silent, "-i", mus]; fc = []; mix = ["[1:a]volume=" + ("0.18" if voices_ok else "0.5") + "[m]"]; labels = ["[m]"]; k = 2; start = 0.0
    for i, a in enumerate(auds):
        if a:
            inputs += ["-i", a]; ms = int((start + 0.5) * 1000)
            mix.append(f"[{k}:a]adelay={ms}|{ms},volume=1.6[a{i}]"); labels.append(f"[a{i}]"); k += 1
        start += durs[i]
    graph = ";".join(mix) + ";" + "".join(labels) + f"amix=inputs={len(labels)}:duration=first:normalize=0,alimiter=limit=0.95[aout]"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", graph, "-map", "0:v", "-map", "[aout]", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", tmp], check=True)
    os.replace(tmp, out)
    thumb = os.path.join(workdir, "cover.jpg"); E.cover(cx, sp, thumb)
    return {"video": out, "thumb": thumb, "duration": total, "voice": voices_ok, "caption": sp.get("caption", ""), "title": sp.get("product", "")}


if __name__ == "__main__":
    import sys
    key, lang = sys.argv[1], sys.argv[2]
    r = build_video(key, lang, f"/tmp/b_{key}_{lang}", voice=("--novoice" not in sys.argv)); print(json.dumps(r, ensure_ascii=False))
