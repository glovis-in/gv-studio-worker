"""प्रयोग: Cloudflare के बिना — GitHub के अपने कंप्यूटर (CPU) पर खुला मॉडल + स्थानीय जाँच। समय नापना।"""
import glob, json, os, sys, time, io
import torch
from PIL import Image
os.makedirs("out", exist_ok=True)
torch.set_num_threads(os.cpu_count() or 4)
LOG = []
def log(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); LOG.append(s)
log("cpus", os.cpu_count(), "torch", torch.__version__)

RULE = ("one or two main people only, each fully inside the frame from head to toe, clearly separated, natural correct anatomy; "
        "plain blank walls and boards; vertical frame")
STY = {"3d": "stylised 3D animated film still, high quality CGI, friendly Indian characters with warm brown skin in Indian clothes, warm cinematic light",
       "real": "photorealistic documentary photograph, natural light, ordinary Indian people in everyday Indian clothes"}
PROMPTS = [("students", "Indian college students walking in front of a modern institute building with green lawns"),
           ("farmer", "An Indian farmer in a green field looking at his smartphone")]
NEG = "text, letters, watermark, deformed, extra limbs, missing head, headless, blurry, bad anatomy, extra fingers, crowd"

# ---- 1) चित्र: SSD-1B (Apache-2.0) + LCM-LoRA, 4 कदम
t0 = time.time()
from diffusers import StableDiffusionXLPipeline, LCMScheduler
pipe = StableDiffusionXLPipeline.from_pretrained("segmind/SSD-1B", torch_dtype=torch.float32, use_safetensors=True)
pipe.scheduler = LCMScheduler.from_config(pipe.scheduler.config)
pipe.load_lora_weights("latent-consistency/lcm-lora-ssd-1b")
pipe.fuse_lora()
log("load_sec", round(time.time() - t0))
for name, p in PROMPTS:
    for look in ("3d", "real"):
        for steps in (4, 6):
            t = time.time()
            g = torch.Generator().manual_seed(11)
            im = pipe(prompt=f"{p}, {STY[look]}, {RULE}", negative_prompt=NEG, num_inference_steps=steps, guidance_scale=1.0,
                      width=576, height=1024, generator=g).images[0]
            fn = f"out/cpu_{name}_{look}_s{steps}.jpg"
            im.save(fn, quality=90)
            log("GEN", fn, round(time.time() - t, 1), "sec")
del pipe
import gc; gc.collect()

# ---- 2) लिखावट: RapidOCR (Apache-2.0)
from rapidocr_onnxruntime import RapidOCR
ocr = RapidOCR()
files = sorted(glob.glob("tools/qa_inputs/*.jpg")) + sorted(glob.glob("out/cpu_*.jpg"))
for f in files:
    t = time.time()
    res, _ = ocr(f)
    txt = [(r[1], round(float(r[2]), 2)) for r in (res or []) if float(r[2]) > 0.5]
    log("OCR", os.path.basename(f), round(time.time() - t, 1), json.dumps(txt, ensure_ascii=False)[:200])

# ---- 3) सिर/अंग: SmolVLM (Apache-2.0), बिना remote code
from transformers import AutoProcessor, AutoModelForVision2Seq
Q = ("Look at every person in this picture one by one. Is there any person whose head is missing or replaced by background, "
     "or whose body is broken, melted or has extra or missing limbs? Answer with one word, YES or NO, then a short reason.")
for mid in ("HuggingFaceTB/SmolVLM-500M-Instruct", "HuggingFaceTB/SmolVLM-Instruct"):
    t0 = time.time()
    proc = AutoProcessor.from_pretrained(mid)
    model = AutoModelForVision2Seq.from_pretrained(mid, torch_dtype=torch.float32)
    log("VLM load", mid, round(time.time() - t0))
    for f in files:
        t = time.time()
        img = Image.open(f).convert("RGB"); img.thumbnail((768, 768))
        msgs = [{"role": "user", "content": [{"type": "image"}, {"type": "text", "text": Q}]}]
        prompt = proc.apply_chat_template(msgs, add_generation_prompt=True)
        inp = proc(text=prompt, images=[img], return_tensors="pt")
        with torch.no_grad():
            out = model.generate(**inp, max_new_tokens=40, do_sample=False)
        ans = proc.batch_decode(out[:, inp["input_ids"].shape[1]:], skip_special_tokens=True)[0].strip()
        log("VLM", mid.split("/")[-1], os.path.basename(f), round(time.time() - t, 1), ans[:160].replace("\n", " "))
    del model; gc.collect()

# ---- 4) Pollinations बिना कुंजी: अब भी चलता है?
import requests
for url in ("https://image.pollinations.ai/prompt/indian%20farmer%20in%20field?width=512&height=896&nologo=true&model=flux",
            "https://gen.pollinations.ai/image/indian%20farmer%20in%20field?width=512&height=896&model=flux"):
    try:
        r = requests.get(url, timeout=120)
        log("POLL", url[:40], r.status_code, r.headers.get("content-type"), r.text[:150] if not r.headers.get("content-type", "").startswith("image") else len(r.content))
    except Exception as e:
        log("POLL", url[:40], "ERR", e)
open("out/cpu_log.txt", "w").write("\n".join(LOG))
