"""सिर्फ़ नमूने के लिए (sample/scenic ब्रांच): दोनों लुक की एक-एक वीडियो, पैनल को छुए बिना।"""
import json, os, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import build, flat2d, scenic

F = {"name": "मध्य प्रदेश के 4 बड़े शिक्षा संस्थान", "tag": "छात्रों के लिए",
     "pain": "अच्छे कॉलेज की तलाश में छात्र अक्सर दूसरे राज्यों तक जाते हैं।",
     "f1": "IIT इंदौर|इंजीनियरिंग और शोध के लिए देश के अग्रणी संस्थानों में।",
     "f2": "IISER भोपाल|विज्ञान की पढ़ाई और शोध के लिए जाना जाता है।",
     "f3": "AIIMS भोपाल|चिकित्सा शिक्षा और इलाज, दोनों में आगे।",
     "solution": "सही जानकारी से सही संस्थान चुनना आसान होता है।",
     "cta": "ऐसी जानकारी के लिए जुड़े रहें।",
     "caption": "मध्य प्रदेश के बड़े शिक्षा संस्थान #शिक्षा #MadhyaPradesh"}
os.makedirs("out", exist_ok=True)
for look in sys.argv[1:] or ["3d", "real"]:
    spec = flat2d.explainer_spec(F, "hi", "")
    r = scenic.build_scenic(spec, look, "hi", f"/tmp/s_{look}", True, "f", build.tts, build.dur_of, build.music)
    shutil.copy(r["video"], f"out/sample_{look}.mp4")
    shutil.copy(r["thumb"], f"out/sample_{look}.jpg")
    print(look, json.dumps({k: r[k] for k in ("duration", "voice", "sources")}, ensure_ascii=False))
    import imgguard as _g
    with open("out/units.txt", "a") as fh:
        fh.write(f"{look}: {_g.summary()}\n")
    for k, fn in enumerate(sorted(os.listdir(f"/tmp/s_{look}"))):
        if fn.startswith("b") and fn.endswith(".jpg"):
            shutil.copy(f"/tmp/s_{look}/{fn}", f"out/{look}_{fn}")
# जाँच-मॉडल ग़लती से अच्छे चित्र तो नहीं ठुकराता (और खराब पकड़ता है)?
import glob, imgguard
rows = []
for f in sorted(glob.glob("tools/qa_inputs/*.jpg")):
    ok, why = imgguard.check(open(f, "rb").read())
    rows.append(f"{os.path.basename(f)}: {ok} {why}")
open("out/qa_inputs.txt", "w").write("\n".join(rows))
print("\n".join(rows))
