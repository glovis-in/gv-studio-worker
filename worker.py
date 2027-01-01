"""Global Vision Studio — GitHub Actions वर्कर: पैनल से काम लेता है → वीडियो बनाता है → पैनल पर अपलोड करता है।"""
import json, os, shutil, sys, time, traceback
import requests
import build, custom

PANEL = os.environ.get("PANEL_URL", "").rstrip("/")
KEY = os.environ.get("WORKER_KEY", "")
H = {"X-Worker-Key": KEY}


def api(a, **kw):
    r = requests.post(f"{PANEL}/api.php?a={a}", headers=H, timeout=120, **kw)
    r.raise_for_status(); return r.json()


def main():
    if not PANEL or not KEY:
        print("PANEL_URL / WORKER_KEY secrets नहीं मिले"); sys.exit(1)
    done = 0
    while done < 6:
        j = api("claim", data={"x": 1})
        if not j.get("job"):
            print("कोई काम नहीं।"); break
        job = j["job"]; jid = job["id"]; print("काम", jid, job.get("product"), job.get("lang"))
        wd = f"/tmp/job{jid}"
        try:
            lang = job["lang"]
            if job["product"] == "yojana":   # शासकीय योजना (yojana.py)
                import yojana
                r = yojana.build(json.loads(job["fields"] or "{}"), wd, job.get("voice_kind", "f"))
            elif str(job["product"]).startswith("explainer"):   # फ्लैट 2D एक्सप्लेनर (flat2d.py)
                import flat2d
                spec = flat2d.explainer_spec(flat2d.topic_fields(json.loads(job["fields"] or "{}"), lang), lang, {"explainer_myth": "myth", "explainer_3": "list3"}.get(job["product"], ""))
                if job["product"] in ("explainer_sketch", "explainer_chalk"):   # स्टिक-फ़िगर कहानी
                    spec["sketch"] = job["product"].split("_")[1]
                if job["product"] in ("explainer_3d", "explainer_real"):   # चित्र/क्लिप वाला एक्सप्लेनर (scenic.py)
                    import scenic
                    r = scenic.build_scenic(spec, "3d" if job["product"] == "explainer_3d" else "real", lang, wd,
                                            bool(int(job.get("voice", 1))), job.get("voice_kind", "f"), build.tts, build.dur_of, build.music)
                else:
                    r = flat2d.build_explainer(spec, lang, wd, bool(int(job.get("voice", 1))), job.get("voice_kind", "f"),
                                               build.tts, build.dur_of, build.music)
            else:
                if job["product"] == "custom":
                    spec = custom.custom_spec(json.loads(job["fields"] or "{}"), lang)
                else:
                    spec = job["product"]
                r = build.build_video(spec, lang, wd, voice=bool(int(job.get("voice", 1))), voice_kind=job.get("voice_kind", "f"))
            with open(r["video"], "rb") as v, open(r["thumb"], "rb") as t:
                api("upload", data={"id": jid, "caption": job.get("caption") or r["caption"], "title": r["title"], "duration": f'{r["duration"]:.1f}', "voice": int(r["voice"])},
                    files={"video": ("v.mp4", v, "video/mp4"), "thumb": ("t.jpg", t, "image/jpeg")})
            print("पूरा", jid)
        except Exception as e:
            traceback.print_exc()
            try: api("fail", data={"id": jid, "err": str(e)[:300]})
            except Exception: pass
        shutil.rmtree(wd, ignore_errors=True); done += 1
    # पोस्टिंग का बैकअप ट्रिगर (पैनल में शेड्यूल्ड पोस्ट हों तो)
    try:
        requests.get(f"{PANEL}/cron.php", params={"key": KEY}, timeout=300); print("cron ping ठीक")
    except Exception as e:
        print("cron ping विफल:", e)


if __name__ == "__main__":
    main()
