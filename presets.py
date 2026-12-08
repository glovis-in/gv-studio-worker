"""प्रोडक्ट प्रीसेट: हर प्रोडक्ट के लिए EN/HI दृश्य-सूची + नैरेशन + कैप्शन। पैनल से नया स्पेक भी (JSON) आ सकता है।"""
BRAND = {"name": "Global Vision", "url": "glovis.in", "phone": "9893144651",
         "tagline_en": "Innovative IT Consultancy · India", "tagline_hi": "इनोवेटिव आईटी कंसल्टेंसी · भारत"}


def mk(en, hi):
    return {"en": en, "hi": hi}


def P(key, name_en, name_hi, tag_en, tag_hi, hook_en, hook_hi, sc_en, sc_hi, cap_en, cap_hi):
    return {"key": key, "name": mk(name_en, name_hi), "hook": mk(hook_en, hook_hi), "tag": mk(tag_en, tag_hi),
            "scenes": mk(sc_en, sc_hi), "caption": mk(cap_en, cap_hi)}


def trio(a, b, c, ca="cyan", cb="green", cc="yellow"):
    return [{"h": a[0], "s": a[1], "c": ca}, {"h": b[0], "s": b[1], "c": cb}, {"h": c[0], "s": c[1], "c": cc}]


PRODUCTS = {}


def add(p):
    PRODUCTS[p["key"]] = p


# ---------- School Fee ----------
add(P("school_fee", "School Fee Software", "स्कूल फ़ीस सॉफ़्टवेयर", "School Fee Collection App", "स्कूल फ़ीस कलेक्शन ऐप",
      "Fee collection made effortless", "फ़ीस कलेक्शन अब आसान",
      [{"type": "problem", "title": "Fee collection = headache?", "subtitle": "Registers, reminders, confusion", "prop_label": "Fee Register", "notes": ["Rs pending", "Late fees?", "Where is the receipt?"], "queue_label": "waiting...", "say": "Collecting school fees on paper? Registers, reminders and endless queues."},
       {"type": "phone", "title": "Pay in seconds,", "subtitle": "from the parent's phone", "header": "School Fee", "card1": "Aarav · Class 6", "card2": "Rs 4,500", "chips": ["UPI", "Card", "Net Banking"], "button": "Pay Now", "success": "PAID", "footer": "Receipt sent", "say": "Parents pay online in seconds, and the receipt reaches them instantly."},
       {"type": "stats", "title": "The school sees everything", "subtitle": "in one dashboard", "label": "Total collected", "prefix": "Rs ", "value": 485000, "chip": "98% paid", "bar_labels": ["Jul", "Aug", "Sep", "Oct", "Nov", "Dec"], "line1": "No registers. No reminders.", "line2": "No confusion.", "say": "The school sees every payment live. No registers, no reminders, no confusion."},
       {"type": "end", "product_line": "School Fee Management Software", "lines": ["Online payment · instant receipts", "Parent and admin dashboards"], "say": "Global Vision School Fee Software. Visit glovis dot in."}],
      [{"type": "problem", "title": "फ़ीस वसूली = सिरदर्द?", "subtitle": "रजिस्टर, रिमाइंडर और उलझन", "prop_label": "फ़ीस रजिस्टर", "notes": ["बकाया राशि", "लेट फ़ीस?", "रसीद कहाँ है?"], "queue_label": "इंतज़ार...", "say": "स्कूल की फ़ीस आज भी रजिस्टर में? रिमाइंडर, कतारें और झंझट।"},
       {"type": "phone", "title": "सेकंडों में भुगतान,", "subtitle": "अभिभावक के मोबाइल से", "header": "स्कूल फ़ीस", "card1": "आरव · कक्षा 6", "card2": "रु 4,500", "chips": ["यूपीआई", "कार्ड", "नेट बैंकिंग"], "button": "अभी भुगतान", "success": "भुगतान हुआ", "footer": "रसीद भेज दी गई", "say": "अभिभावक सेकंडों में ऑनलाइन फ़ीस भरते हैं और रसीद तुरंत मिल जाती है।"},
       {"type": "stats", "title": "स्कूल को सब कुछ दिखता है", "subtitle": "एक ही डैशबोर्ड में", "label": "कुल वसूली", "prefix": "रु ", "value": 485000, "chip": "98% जमा", "bar_labels": ["जुल", "अग", "सित", "अक्त", "नव", "दिस"], "line1": "न रजिस्टर, न रिमाइंडर,", "line2": "न कोई उलझन।", "say": "स्कूल हर भुगतान लाइव देखता है। न रजिस्टर, न रिमाइंडर, न उलझन।"},
       {"type": "end", "product_line": "स्कूल फ़ीस मैनेजमेंट सॉफ़्टवेयर", "lines": ["ऑनलाइन भुगतान · तुरंत रसीद", "अभिभावक और एडमिन डैशबोर्ड"], "say": "ग्लोबल विज़न स्कूल फ़ीस सॉफ़्टवेयर। ग्लोविस डॉट इन पर आइए।"}],
      "School fees, simplified. Parents pay online, schools see every rupee live.\n\nBuilt by Global Vision, an innovative IT consultancy from India.\nglovis.in | 9893144651\n\n#SchoolManagement #EdTech #FeeCollection #GlobalVision #MadeInIndia",
      "स्कूल फ़ीस अब आसान। अभिभावक ऑनलाइन भुगतान करें, स्कूल हर रुपया लाइव देखे।\n\nग्लोबल विज़न द्वारा निर्मित।\nglovis.in | 9893144651\n\n#स्कूल #फ़ीस #GlobalVision #MadeInIndia"))

# ---------- Colony ----------
add(P("colony", "Colony Management App", "कॉलोनी मैनेजमेंट ऐप", "Smart Colony App", "स्मार्ट कॉलोनी ऐप",
      "Your colony, in your pocket", "आपकी कॉलोनी, आपकी जेब में",
      [{"type": "problem", "title": "Who is at the gate?", "subtitle": "Registers, calls, no record", "prop_label": "Visitor Book", "notes": ["Who is this?", "Dues unpaid?", "Notice missed"], "queue_label": "visitors...", "say": "Visitors at the gate, dues in a notebook, notices lost in chats. Sound familiar?"},
       {"type": "phone", "title": "Allow or deny,", "subtitle": "right from your phone", "header": "Gate Entry", "card1": "Visitor at gate", "card2": "Delivery · 4:30pm", "chips": ["Guest", "Delivery", "Cab"], "button": "Allow Entry", "success": "ALLOWED", "footer": "Logged with time", "say": "A visitor arrives. Allow or deny from your phone, and every entry is logged."},
       {"type": "cards", "title": "Dues, notices, expenses", "subtitle": "all in one app", "cards": trio(["Maintenance · House 12", "Paid"], ["Notice", "Water supply off Sunday 10 to 12"], ["Expenses", "Guard and supervisor salary"], "green", "yellow", "cyan"), "footer": "Clear to every owner", "say": "Maintenance dues, notices and colony expenses, transparent to every owner."},
       {"type": "end", "product_line": "Colony Management App", "lines": ["Gate entry · dues · notices · expenses", "Works on any phone"], "say": "Global Vision Colony App. Visit glovis dot in."}],
      [{"type": "problem", "title": "गेट पर कौन है?", "subtitle": "रजिस्टर, फ़ोन कॉल, कोई रिकॉर्ड नहीं", "prop_label": "विज़िटर बुक", "notes": ["ये कौन है?", "बकाया बाकी?", "नोटिस छूटा"], "queue_label": "आगंतुक...", "say": "गेट पर मेहमान, कॉपी में बकाया और चैट में खोए नोटिस। जाना-पहचाना लगता है?"},
       {"type": "phone", "title": "अनुमति दें या मना करें,", "subtitle": "अपने मोबाइल से", "header": "गेट एंट्री", "card1": "गेट पर आगंतुक", "card2": "डिलीवरी · 4:30 बजे", "chips": ["मेहमान", "डिलीवरी", "कैब"], "button": "प्रवेश दें", "success": "अनुमति मिली", "footer": "समय सहित दर्ज", "say": "कोई आता है तो मोबाइल से अनुमति दें या मना करें, हर प्रवेश दर्ज रहता है।"},
       {"type": "cards", "title": "बकाया, नोटिस, खर्च", "subtitle": "सब एक ही ऐप में", "cards": trio(["रखरखाव · मकान 12", "जमा"], ["नोटिस", "रविवार 10 से 12 पानी बंद"], ["खर्च", "गार्ड व सुपरवाइज़र वेतन"], "green", "yellow", "cyan"), "footer": "हर मालिक को साफ़ हिसाब", "say": "रखरखाव का बकाया, नोटिस और कॉलोनी का खर्च, हर मालिक के सामने साफ़।"},
       {"type": "end", "product_line": "कॉलोनी मैनेजमेंट ऐप", "lines": ["गेट एंट्री · बकाया · नोटिस · खर्च", "हर फ़ोन पर चलता है"], "say": "ग्लोबल विज़न कॉलोनी ऐप। ग्लोविस डॉट इन पर आइए।"}],
      "Gate entry, maintenance dues, notices and expenses, all in one app for your colony.\n\nglovis.in | 9893144651\n\n#ColonyApp #SmartSociety #GlobalVision #MadeInIndia",
      "गेट एंट्री, रखरखाव बकाया, नोटिस और खर्च, कॉलोनी के लिए सब एक ऐप में।\n\nglovis.in | 9893144651\n\n#कॉलोनी #GlobalVision #MadeInIndia"))


def simple(key, ne, nh, te, th, hooke, hookh, pe, ph, probe, probh, notee, noteh, cardse, cardsh, he, hh, ce, ch, stat_e=None, stat_h=None):
    """सरल 4-दृश्य ढाँचा: समस्या → फ़ोन (ऐप) → कार्ड → अंत।"""
    def pack(lang):
        L = lang == "en"
        return [{"type": "problem", "title": (probe if L else probh)[0], "subtitle": (probe if L else probh)[1], "prop_label": (probe if L else probh)[2], "notes": (notee if L else noteh), "queue_label": "..." , "say": (probe if L else probh)[3]},
                {"type": "phone", "title": (pe if L else ph)[0], "subtitle": (pe if L else ph)[1], "header": (pe if L else ph)[2], "card1": (pe if L else ph)[3], "card2": (pe if L else ph)[4], "chips": (pe if L else ph)[5], "button": (pe if L else ph)[6], "success": (pe if L else ph)[7], "footer": (pe if L else ph)[8], "say": (pe if L else ph)[9]},
                {"type": "cards", "title": (cardse if L else cardsh)[0], "subtitle": (cardse if L else cardsh)[1], "cards": (cardse if L else cardsh)[2], "footer": (cardse if L else cardsh)[3], "say": (cardse if L else cardsh)[4]},
                {"type": "end", "product_line": (ne if L else nh), "lines": (he if L else hh), "say": ("Global Vision " + ne + ". Visit glovis dot in.") if L else ("ग्लोबल विज़न " + nh + "। ग्लोविस डॉट इन पर आइए।")}]
    add(P(key, ne, nh, te, th, hooke, hookh, pack("en"), pack("hi"), ce, ch))


simple("billing", "Billing and Invoice Software", "बिलिंग और इनवॉइस सॉफ़्टवेयर", "Billing App", "बिलिंग ऐप", "Bills in seconds", "सेकंडों में बिल",
       ["Bill in seconds,", "GST ready", "New Bill", "Customer: R. Verma", "Rs 2,360", ["Cash", "UPI", "Card"], "Print Bill", "SAVED", "Invoice shared on WhatsApp", "Create a GST bill in seconds and share it on WhatsApp."],
       ["सेकंडों में बिल,", "जीएसटी तैयार", "नया बिल", "ग्राहक: आर. वर्मा", "रु 2,360", ["नकद", "यूपीआई", "कार्ड"], "बिल छापें", "सेव हुआ", "बिल व्हाट्सऐप पर भेजा", "जीएसटी बिल सेकंडों में बनाइए और व्हाट्सऐप पर भेजिए।"],
       ("Billing by hand?", "Slow, error-prone", "Bill Book", "Still writing bills by hand? Slow, and full of mistakes."),
       ("हाथ से बिल?", "धीमा और ग़लतियों भरा", "बिल बुक", "आज भी हाथ से बिल लिख रहे हैं? धीमा और ग़लतियों से भरा।"),
       ["Wrong total?", "GST confusion", "Stock mismatch"], ["जोड़ ग़लत?", "जीएसटी उलझन", "स्टॉक गड़बड़"],
       ("Sales, stock, dues", "one clear view", trio(["Today's Sales", "Rs 48,200"], ["Low Stock", "5 items"], ["Pending Dues", "12 customers"], "green", "yellow", "pink"), "Know your business daily", "Daily sales, low stock and pending dues at a glance."),
       ("बिक्री, स्टॉक, बकाया", "एक नज़र में", trio(["आज की बिक्री", "रु 48,200"], ["कम स्टॉक", "5 आइटम"], ["बकाया", "12 ग्राहक"], "green", "yellow", "pink"), "रोज़ जानिए अपना कारोबार", "रोज़ की बिक्री, कम स्टॉक और बकाया एक नज़र में।"),
       ["GST invoices · stock · dues", "Works on phone and computer"], ["जीएसटी बिल · स्टॉक · बकाया", "फ़ोन और कंप्यूटर दोनों पर"],
       "GST billing, stock and dues in one simple app.\n\nglovis.in | 9893144651\n\n#Billing #GST #SmallBusiness #GlobalVision", "जीएसटी बिलिंग, स्टॉक और बकाया, एक सरल ऐप में।\n\nglovis.in | 9893144651\n\n#बिलिंग #जीएसटी #GlobalVision")

simple("clinic", "Clinic Management Software", "क्लिनिक मैनेजमेंट सॉफ़्टवेयर", "Clinic App", "क्लिनिक ऐप", "Appointments without the queue", "बिना कतार अपॉइंटमेंट",
       ["Book in a tap,", "no waiting in line", "Appointment", "Dr. Sharma · Tue", "11:30 AM", ["Today", "Tue", "Wed"], "Book Slot", "BOOKED", "Reminder on WhatsApp", "Patients book a slot in a tap and get a reminder."],
       ["एक टैप में बुकिंग,", "कतार में इंतज़ार नहीं", "अपॉइंटमेंट", "डॉ. शर्मा · मंगल", "11:30 बजे", ["आज", "मंगल", "बुध"], "स्लॉट बुक करें", "बुक हो गया", "व्हाट्सऐप पर रिमाइंडर", "मरीज़ एक टैप में स्लॉट बुक करते हैं और रिमाइंडर पाते हैं।"],
       ("Crowded waiting room?", "Files lost, time wasted", "Patient Files", "A crowded waiting room and files you cannot find?"),
       ("भीड़ भरा वेटिंग रूम?", "फ़ाइलें गुम, समय बर्बाद", "मरीज़ फ़ाइलें", "वेटिंग रूम में भीड़ और फ़ाइलें ढूँढे नहीं मिलतीं?"),
       ["Long queue", "File missing", "No follow-up"], ["लंबी कतार", "फ़ाइल गुम", "फ़ॉलो-अप नहीं"],
       ("Records, visits, bills", "organised", trio(["Patient History", "All visits saved"], ["Prescriptions", "Print or share"], ["Follow-ups", "Auto reminders"], "cyan", "green", "yellow"), "Care, without the chaos", "Patient history, prescriptions and follow-ups in one place."),
       ("रिकॉर्ड, विज़िट, बिल", "व्यवस्थित", trio(["मरीज़ का इतिहास", "हर विज़िट सुरक्षित"], ["पर्चियाँ", "छापें या भेजें"], ["फ़ॉलो-अप", "अपने आप रिमाइंडर"], "cyan", "green", "yellow"), "सेवा, बिना अफ़रा-तफ़री", "मरीज़ का इतिहास, पर्चियाँ और फ़ॉलो-अप एक जगह।"),
       ["Appointments · records · billing", "Built for Indian clinics"], ["अपॉइंटमेंट · रिकॉर्ड · बिलिंग", "भारतीय क्लिनिकों के लिए"],
       "Appointments, patient records and billing for your clinic.\n\nglovis.in | 9893144651\n\n#Clinic #Healthcare #GlobalVision", "आपके क्लिनिक के लिए अपॉइंटमेंट, मरीज़ रिकॉर्ड और बिलिंग।\n\nglovis.in | 9893144651\n\n#क्लिनिक #GlobalVision")

simple("medical_store", "Medical Store Software", "मेडिकल स्टोर सॉफ़्टवेयर", "Medical Store App", "मेडिकल स्टोर ऐप", "Never miss an expiry again", "एक्सपायरी कभी न चूकें",
       ["Scan, bill, done,", "stock updates itself", "Medicine Bill", "Paracetamol x 2", "Rs 64", ["Batch", "Expiry", "GST"], "Generate Bill", "BILLED", "Stock reduced automatically", "Scan, bill, done, and stock updates by itself."],
       ["स्कैन, बिल, बस,", "स्टॉक अपने आप घटता है", "दवा बिल", "पैरासिटामोल x 2", "रु 64", ["बैच", "एक्सपायरी", "जीएसटी"], "बिल बनाएँ", "बिल बना", "स्टॉक अपने आप कम हुआ", "स्कैन करें, बिल बनाएँ, और स्टॉक अपने आप अपडेट।"],
       ("Expired medicine?", "Loss you can avoid", "Stock Register", "Expired medicines sitting on the shelf? An avoidable loss."),
       ("एक्सपायर दवाएँ?", "ऐसा नुकसान जो बच सकता है", "स्टॉक रजिस्टर", "शेल्फ़ पर एक्सपायर दवाएँ? ऐसा नुकसान जो बचाया जा सकता है।"),
       ["Expired batch", "Out of stock", "Rate mismatch"], ["एक्सपायर बैच", "स्टॉक ख़त्म", "रेट में फ़र्क़"],
       ("Alerts that save money", "before it is too late", trio(["Expiring in 30 days", "8 batches"], ["Low Stock", "12 medicines"], ["Today's Sales", "Rs 31,400"], "pink", "yellow", "green"), "Protect your margin", "Expiry and low-stock alerts protect your margin."),
       ("अलर्ट जो पैसे बचाएँ", "देर होने से पहले", trio(["30 दिन में एक्सपायर", "8 बैच"], ["कम स्टॉक", "12 दवाएँ"], ["आज की बिक्री", "रु 31,400"], "pink", "yellow", "green"), "अपना मुनाफ़ा बचाइए", "एक्सपायरी और कम स्टॉक अलर्ट आपका मुनाफ़ा बचाते हैं।"),
       ["Billing · batch · expiry alerts", "Made for medical stores"], ["बिलिंग · बैच · एक्सपायरी अलर्ट", "मेडिकल स्टोर के लिए"],
       "Batch, expiry and stock control for medical stores.\n\nglovis.in | 9893144651\n\n#MedicalStore #Pharmacy #GlobalVision", "मेडिकल स्टोर के लिए बैच, एक्सपायरी और स्टॉक नियंत्रण।\n\nglovis.in | 9893144651\n\n#मेडिकलस्टोर #GlobalVision")

simple("car_wash", "Car and Bike Wash Software", "कार-बाइक वॉश सॉफ़्टवेयर", "Wash Centre App", "वॉश सेंटर ऐप", "Run your wash centre smartly", "वॉश सेंटर चलाइए स्मार्ट तरीके से",
       ["Token in seconds,", "customer gets an update", "New Job", "MP 17 AB 1234 · Car", "Rs 350", ["Wash", "Foam", "Polish"], "Create Token", "TOKEN 17", "SMS sent: ready by 4 pm", "Create a token in seconds and keep the customer informed."],
       ["सेकंडों में टोकन,", "ग्राहक को अपडेट", "नया काम", "MP 17 AB 1234 · कार", "रु 350", ["वॉश", "फ़ोम", "पॉलिश"], "टोकन बनाएँ", "टोकन 17", "एसएमएस: 4 बजे तैयार", "सेकंडों में टोकन बनाइए और ग्राहक को ख़बर दीजिए।"],
       ("Chaos at the wash bay?", "Who is next? Who paid?", "Job Slips", "Who is next? Who has paid? Paper slips everywhere."),
       ("वॉश बे में अफ़रा-तफ़री?", "अगला कौन? पैसा किसने दिया?", "पर्चियाँ", "अगला कौन? भुगतान किसने किया? हर तरफ़ पर्चियाँ।"),
       ["Who is next?", "Paid or not?", "Lost slip"], ["अगला कौन?", "पैसे मिले?", "पर्ची गुम"],
       ("Jobs, staff, earnings", "all tracked", trio(["Today's Jobs", "23 completed"], ["Staff Work", "Auto counted"], ["Earnings", "Rs 12,450"], "cyan", "yellow", "green"), "Every rupee tracked", "Jobs, staff work and earnings tracked automatically."),
       ("काम, स्टाफ़, कमाई", "सब दर्ज", trio(["आज के काम", "23 पूरे"], ["स्टाफ़ का काम", "अपने आप गिनती"], ["कमाई", "रु 12,450"], "cyan", "yellow", "green"), "हर रुपये का हिसाब", "काम, स्टाफ़ और कमाई का हिसाब अपने आप।"),
       ["Tokens · staff · earnings", "Simple on any phone"], ["टोकन · स्टाफ़ · कमाई", "हर फ़ोन पर आसान"],
       "Tokens, staff work and daily earnings for car and bike wash centres.\n\nglovis.in | 9893144651\n\n#CarWash #BikeWash #GlobalVision", "कार-बाइक वॉश सेंटर के लिए टोकन, स्टाफ़ और रोज़ की कमाई।\n\nglovis.in | 9893144651\n\n#कारवॉश #GlobalVision")

simple("gp_reporting", "Gram Panchayat Reporting", "ग्राम पंचायत रिपोर्टिंग", "GP Reporting System", "जीपी रिपोर्टिंग सिस्टम", "Village data, verified", "गाँव का डेटा, सत्यापित",
       ["Verify in one call,", "record in one tap", "GP Verify", "Sarpanch · Ward 4", "9XXXXXXX10", ["Correct", "Wrong", "No answer"], "Mark Verified", "VERIFIED", "Saved with caller and time", "Telecallers verify and record contacts in one tap."],
       ["एक कॉल में सत्यापन,", "एक टैप में दर्ज", "जीपी सत्यापन", "सरपंच · वार्ड 4", "9XXXXXXX10", ["सही", "ग़लत", "जवाब नहीं"], "सत्यापित करें", "सत्यापित", "कॉलर और समय सहित दर्ज", "टेलीकॉलर एक कॉल में सत्यापन करते हैं और एक टैप में दर्ज।"],
       ("Wrong numbers, old lists?", "Data nobody trusts", "Old List", "Old lists, wrong numbers. Data nobody can trust."),
       ("पुरानी सूची, ग़लत नंबर?", "ऐसा डेटा जिस पर भरोसा नहीं", "पुरानी सूची", "पुरानी सूचियाँ और ग़लत नंबर। ऐसा डेटा जिस पर कोई भरोसा न करे।"),
       ["Wrong number", "Old list", "No record"], ["ग़लत नंबर", "पुरानी सूची", "रिकॉर्ड नहीं"],
       ("Progress by district", "live for supervisors", trio(["Verified Today", "1,240 contacts"], ["Pending", "district-wise"], ["Reports", "Download anytime"], "green", "yellow", "cyan"), "Clean, trusted data", "Supervisors see live progress, district by district."),
       ("ज़िलेवार प्रगति", "सुपरवाइज़र के लिए लाइव", trio(["आज सत्यापित", "1,240 संपर्क"], ["बाकी", "ज़िलेवार"], ["रिपोर्ट", "कभी भी डाउनलोड"], "green", "yellow", "cyan"), "साफ़ और भरोसेमंद डेटा", "सुपरवाइज़र ज़िले-दर-ज़िले लाइव प्रगति देखते हैं।"),
       ["Verification · reports · dashboards", "Built for field teams"], ["सत्यापन · रिपोर्ट · डैशबोर्ड", "फ़ील्ड टीमों के लिए"],
       "Verified village contact data with live dashboards.\n\nglovis.in | 9893144651\n\n#GramPanchayat #Governance #GlobalVision", "लाइव डैशबोर्ड के साथ सत्यापित गाँव का संपर्क डेटा।\n\nglovis.in | 9893144651\n\n#ग्रामपंचायत #GlobalVision")

simple("quiz", "Quiz App for Schools", "स्कूलों के लिए क्विज़ ऐप", "Quiz App", "क्विज़ ऐप", "Learning that feels like a game", "सीखना, खेल जैसा",
       ["Play, learn,", "score instantly", "Quiz Time", "Q3. Capital of India?", "New Delhi", ["A", "B", "C"], "Submit", "CORRECT", "+10 points", "Students play, learn and see their score instantly."],
       ["खेलो, सीखो,", "स्कोर तुरंत", "क्विज़ टाइम", "प्र3. भारत की राजधानी?", "नई दिल्ली", ["अ", "ब", "स"], "जमा करें", "सही जवाब", "+10 अंक", "बच्चे खेलते हुए सीखते हैं और स्कोर तुरंत देखते हैं।"],
       ("Boring revision?", "Students switch off", "Textbook", "Boring revision. Students switch off."),
       ("उबाऊ दोहराव?", "बच्चों का मन नहीं लगता", "किताब", "उबाऊ दोहराव। बच्चों का मन नहीं लगता।"),
       ["Boring", "No feedback", "Low interest"], ["उबाऊ", "फ़ीडबैक नहीं", "रुचि कम"],
       ("Teachers track progress", "class by class", trio(["Class 6 Average", "78%"], ["Top Scorer", "Aarav"], ["Weak Topics", "Fractions"], "cyan", "green", "yellow"), "Learning that sticks", "Teachers see averages, toppers and weak topics."),
       ("शिक्षक देखें प्रगति", "कक्षा-दर-कक्षा", trio(["कक्षा 6 औसत", "78%"], ["टॉपर", "आरव"], ["कमज़ोर विषय", "भिन्न"], "cyan", "green", "yellow"), "ऐसी पढ़ाई जो याद रहे", "शिक्षक औसत, टॉपर और कमज़ोर विषय देखते हैं।"),
       ["Quizzes · scores · progress", "Works on any phone"], ["क्विज़ · स्कोर · प्रगति", "हर फ़ोन पर चलता है"],
       "A quiz app that makes learning feel like a game.\n\nglovis.in | 9893144651\n\n#Quiz #EdTech #GlobalVision", "सीखना बने खेल, ऐसा क्विज़ ऐप।\n\nglovis.in | 9893144651\n\n#क्विज़ #GlobalVision")

simple("bulk_sms", "Bulk SMS and WhatsApp Tool", "बल्क एसएमएस और व्हाट्सऐप टूल", "Bulk Messaging", "बल्क मैसेजिंग", "One message, thousands reached", "एक संदेश, हज़ारों तक",
       ["Send to thousands,", "in one tap", "New Campaign", "Fee reminder", "2,480 contacts", ["SMS", "WhatsApp", "Voice"], "Send Now", "SENT", "Delivery report ready", "Write once and send to thousands in one tap."],
       ["हज़ारों को भेजें,", "एक टैप में", "नया कैंपेन", "फ़ीस रिमाइंडर", "2,480 संपर्क", ["एसएमएस", "व्हाट्सऐप", "वॉइस"], "अभी भेजें", "भेजा गया", "डिलीवरी रिपोर्ट तैयार", "एक बार लिखिए और एक टैप में हज़ारों को भेजिए।"],
       ("Messaging one by one?", "Hours wasted", "Contact List", "Messaging people one by one? Hours wasted."),
       ("एक-एक को मैसेज?", "घंटों की बर्बादी", "संपर्क सूची", "एक-एक करके मैसेज भेज रहे हैं? घंटों की बर्बादी।"),
       ["Too slow", "Who got it?", "Wrong list"], ["बहुत धीमा", "किसे मिला?", "ग़लत सूची"],
       ("Reach, track, repeat", "with clear reports", trio(["Delivered", "2,391"], ["Failed", "89, retry in one tap"], ["Replies", "Tracked"], "green", "yellow", "cyan"), "Communication, simplified", "Delivery reports show who got your message."),
       ("पहुँचें, जाँचें, दोहराएँ", "साफ़ रिपोर्ट के साथ", trio(["पहुँचा", "2,391"], ["विफल", "89, एक टैप में दोबारा"], ["जवाब", "दर्ज"], "green", "yellow", "cyan"), "संवाद हुआ आसान", "डिलीवरी रिपोर्ट बताती है किसे संदेश मिला।"),
       ["SMS · WhatsApp · voice", "Reports on every send"], ["एसएमएस · व्हाट्सऐप · वॉइस", "हर भेजने पर रिपोर्ट"],
       "Bulk SMS, WhatsApp and voice messages with delivery reports.\n\nglovis.in | 9893144651\n\n#BulkSMS #WhatsApp #GlobalVision", "डिलीवरी रिपोर्ट के साथ बल्क एसएमएस, व्हाट्सऐप और वॉइस संदेश।\n\nglovis.in | 9893144651\n\n#बल्कएसएमएस #GlobalVision")

simple("social_tool", "Social Media Studio", "सोशल मीडिया स्टूडियो", "Daily Video and Posting Tool", "रोज़ वीडियो और पोस्टिंग टूल", "A new video every day, automatically", "रोज़ नया वीडियो, अपने आप",
       ["Make, approve,", "post automatically", "Studio", "Product video ready", "Today · 10:00 AM", ["Facebook", "Instagram", "YouTube"], "Schedule", "SCHEDULED", "Posts to all three", "Create a video, approve it, and it posts everywhere on time."],
       ["बनाइए, मंज़ूर कीजिए,", "अपने आप पोस्ट", "स्टूडियो", "प्रोडक्ट वीडियो तैयार", "आज · सुबह 10:00", ["फ़ेसबुक", "इंस्टाग्राम", "यूट्यूब"], "शेड्यूल करें", "शेड्यूल हुआ", "तीनों पर पोस्ट होगा", "वीडियो बनाइए, मंज़ूर कीजिए और समय पर हर जगह पोस्ट।"],
       ("No time to post daily?", "Followers forget you", "Content Plan", "No time to post every day? Followers forget you."),
       ("रोज़ पोस्ट का समय नहीं?", "फ़ॉलोअर्स भूल जाते हैं", "कंटेंट प्लान", "रोज़ पोस्ट करने का समय नहीं? फ़ॉलोअर्स भूल जाते हैं।"),
       ["No time", "Low reach", "Inconsistent"], ["समय नहीं", "पहुँच कम", "अनियमित"],
       ("Draft, approve, schedule", "three simple steps", trio(["1 Draft", "Video made for you"], ["2 Approve", "You stay in control"], ["3 Schedule", "Posts on time"], "cyan", "yellow", "green"), "Consistency builds audience", "Draft, approve, schedule. Consistency builds your audience."),
       ("ड्राफ़्ट, मंज़ूरी, शेड्यूल", "तीन आसान कदम", trio(["1 ड्राफ़्ट", "वीडियो आपके लिए तैयार"], ["2 मंज़ूरी", "नियंत्रण आपके हाथ"], ["3 शेड्यूल", "समय पर पोस्ट"], "cyan", "yellow", "green"), "निरंतरता से बढ़ता है दर्शक वर्ग", "ड्राफ़्ट, मंज़ूरी, शेड्यूल। निरंतरता से दर्शक बढ़ते हैं।"),
       ["Videos · scheduling · auto-posting", "Facebook, Instagram, YouTube"], ["वीडियो · शेड्यूलिंग · ऑटो-पोस्ट", "फ़ेसबुक, इंस्टाग्राम, यूट्यूब"],
       "A video studio that posts to Facebook, Instagram and YouTube for you.\n\nglovis.in | 9893144651\n\n#SocialMedia #Automation #GlobalVision", "फ़ेसबुक, इंस्टाग्राम और यूट्यूब पर आपके लिए पोस्ट करने वाला वीडियो स्टूडियो।\n\nglovis.in | 9893144651\n\n#सोशलमीडिया #GlobalVision")
