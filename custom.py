"""पैनल के 'अपना विषय' फ़ॉर्म से स्पेक बनाता है (नया प्रोडक्ट/ऑफ़र/टिप — कोई भी)।"""


def custom_spec(f, lang):
    g = lambda k, d="": (f.get(k) or d).strip()
    def hs(k):
        a = g(k).split("|", 1); return a[0].strip(), (a[1].strip() if len(a) > 1 else "")
    f1, f2, f3 = hs("f1"), hs("f2"), hs("f3")
    name = g("name", "Global Vision")
    hi = lang == "hi"
    cards = [{"h": x[0], "s": x[1], "c": c} for x, c in ((f1, "cyan"), (f2, "green"), (f3, "yellow")) if x[0]]
    scenes = [
        {"type": "problem", "title": g("pain"), "subtitle": "", "prop_label": "", "prop": "none", "notes": [], "queue_label": "", "say": g("pain")},
        {"type": "phone", "title": g("solution"), "subtitle": "", "header": name, "card1": f1[0], "card2": f1[1] or name, "chips": [], "button": g("cta", "आज़माइए" if hi else "Try now"),
         "success": "हो गया" if hi else "DONE", "footer": "", "say": g("solution")},
        {"type": "cards", "title": name, "subtitle": g("tag"), "cards": cards, "footer": g("footer"), "say": ". ".join(c["h"] for c in cards)},
        {"type": "end", "product_line": name, "lines": [x for x in (g("line1"), g("line2")) if x], "say": ("ग्लोबल विज़न। ग्लोविस डॉट इन पर आइए।" if hi else "Global Vision. Visit glovis dot in.")},
    ]
    return {"product": name, "hook": g("solution"), "scenes": scenes, "caption": g("caption")}
