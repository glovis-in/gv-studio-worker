"""सिर्फ़ नमूने के लिए (sample/scenic ब्रांच): दोनों लुक की एक-एक वीडियो, पैनल को छुए बिना।"""
import json, os, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import build, flat2d, scenic

F = {"name": "मोबाइल-फ़्रेंडली वेबसाइट क्यों ज़रूरी", "tag": "आपके व्यापार के लिए",
     "pain": "आज ज़्यादातर ग्राहक आपकी वेबसाइट मोबाइल फ़ोन पर ही खोलते हैं।",
     "f1": "जल्दी खुलती है|तेज़ वेबसाइट पर ग्राहक ज़्यादा देर रुकते हैं।",
     "f2": "पढ़ने में आसान|छोटी स्क्रीन पर भी साफ़ अक्षर और बड़े बटन।",
     "f3": "खोज में आगे|मोबाइल-फ़्रेंडली साइट Google खोज में बेहतर दिखती है।",
     "solution": "Global Vision आपकी वेबसाइट हर फ़ोन के लिए तैयार करता है।",
     "cta": "आज ही glovis.in पर संपर्क करें।",
     "caption": "क्या आपकी वेबसाइट मोबाइल पर ठीक खुलती है? #GlobalVision #Website #MobileFriendly"}
os.makedirs("out", exist_ok=True)
for look in sys.argv[1:] or ["3d", "real"]:
    spec = flat2d.explainer_spec(F, "hi", "")
    r = scenic.build_scenic(spec, look, "hi", f"/tmp/s_{look}", True, "f", build.tts, build.dur_of, build.music)
    shutil.copy(r["video"], f"out/sample_{look}.mp4")
    shutil.copy(r["thumb"], f"out/sample_{look}.jpg")
    print(look, json.dumps({k: r[k] for k in ("duration", "voice", "sources")}, ensure_ascii=False))
