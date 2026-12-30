import streamlit as st
import json, os, base64, uuid, io, csv, zipfile
from datetime import date
from html import escape
from urllib.parse import quote

st.set_page_config(page_title="Samadhan Mandap Decoration | Koral", page_icon="👑", layout="wide")

# ---------------- सेटिंग्ज ----------------
PHONE = "7057888401"
WA_NUMBER = "91" + PHONE
# दुकानाची अचूक Google Maps लिंक असेल तर ती खाली टाका:
MAP_URL = "https://www.google.com/maps/search/?api=1&query=" + quote("Koral, Maharashtra")

DATA_DIR = "data"
GALLERY_DIR = os.path.join(DATA_DIR, "gallery")
os.makedirs(GALLERY_DIR, exist_ok=True)
CATALOG_FILE = os.path.join(DATA_DIR, "catalog.json")
BOOKINGS_FILE = os.path.join(DATA_DIR, "bookings.json")
GALLERY_FILE = os.path.join(DATA_DIR, "gallery.json")

DEFAULT_CATALOG = [
    {"id":"royal-wedding", "title":"Royal Wedding Mandap", "title_mr":"शाही लग्न मंडप", "price":50000,
     "desc":"Stage • Gate • Premium Flower Decoration", "desc_mr":"स्टेज • गेट • प्रीमियम फुलांची सजावट", "image":""},
    {"id":"haldi-mehndi", "title":"Haldi & Mehndi Setup", "title_mr":"हळद आणि मेहेंदी सेटअप", "price":25000,
     "desc":"Yellow Theme • Jhula • Floral Backdrop", "desc_mr":"पिवळी थीम • झुला • फुलांचा बॅकड्रॉप", "image":""},
    {"id":"vip-reception", "title":"VIP Reception Stage", "title_mr":"व्हीआयपी रिसेप्शन स्टेज", "price":75000,
     "desc":"LED Wall • Royal Sofa • Grand Lighting", "desc_mr":"एलईडी वॉल • शाही सोफा • भव्य लाइटिंग", "image":""},
]

# ---------------- भाषा ----------------
T = {
"en": {
 "title":"SAMADHAN MANDAP DECORATION &amp; SOUND SYSTEM", "loc":"KORAL",
 "services":"Lighting • Flower Decoration • Mandap • Stage", "tagline":"Make Every Celebration Royal",
 "call":"Call", "whatsapp":"WhatsApp", "wa_msg":"Hello, I want to enquire about mandap decoration.",
 "admin_panel":"Admin Panel", "pin":"Admin PIN", "pin_info":"Admin features unlock after entering the PIN.",
 "pin_warn":"⚠️ You are using the default PIN (1234). Set ADMIN_PIN in Streamlit Secrets to change it.",
 "gallery":"🏛️ Mandap Gallery", "work":"📸 Our Work", "about":"ℹ️ About",
 "designs":"Our Mandap Designs & Packages", "search":"🔎 Search packages",
 "search_ph":"Search wedding, haldi, stage...", "no_pkg":"No packages found.",
 "book":"📅 Book this package", "cust":"Customer name", "mobile":"Mobile number", "event_date":"Event date",
 "location":"Event location / village", "note":"Additional requirements (optional)", "confirm":"Confirm Booking",
 "err":"Enter customer name and a valid 10-digit mobile number.",
 "thanks":"Thank you! Your booking request has been recorded. We will contact you soon.",
 "work_head":"Photos of our work", "no_work":"No work photos yet.",
 "about_head":"About Samadhan Mandap Decoration & Sound System",
 "about_text":"We make weddings and special occasions memorable with beautiful mandap, stage, gate, lighting, flower decoration and sound system.",
 "loc_text":"**Location:** Koral, Maharashtra", "map":"View on Google Maps",
 "about_enq":"Please submit a booking request from the package gallery for enquiries.",
 "owner_dash":"🔐 Owner Dashboard", "packages":"Packages", "requests":"Booking requests", "new_requests":"New requests",
 "add_tab":"➕ Add package", "manage_tab":"🖼️ Manage packages", "work_tab":"📸 Work photos",
 "bookings_tab":"📋 Bookings", "backup_tab":"💾 Backup",
 "pkg_name":"Package name (English)", "pkg_name_mr":"Package name (Marathi)", "price":"Price (₹)",
 "desc":"Description (English)", "desc_mr":"Description (Marathi)", "upload":"Upload package photo",
 "add_btn":"Add to gallery", "enter_name":"Please enter a package name.", "added":"Package added.",
 "manage_sub":"Edit details, replace/remove photo or delete a package", "empty":"No packages. Add one first.",
 "replace":"Choose replacement photo (optional)", "save":"Save changes", "updated":"Package updated.",
 "confirm_del":"I confirm permanent deletion", "del_pkg":"🗑️ Delete package", "deleted":"Package deleted.",
 "del_photo":"🗑️ Delete photo only", "photo_deleted":"Photo deleted.",
 "work_add":"Add work photos", "work_files":"Choose photos (you can select many)", "work_cap":"Caption (optional)",
 "work_save":"Upload photos", "work_added":"Photos uploaded.", "work_del":"🗑️ Delete", "work_deleted":"Photo deleted.",
 "cust_req":"Customer booking requests", "no_booking":"No booking requests yet.",
 "mobile_l":"Mobile", "event_l":"Event", "loc_l":"Location", "price_l":"Package price", "status_l":"Status",
 "New":"New", "Confirmed":"Confirmed", "note_l":"Note", "mark_conf":"Mark confirmed",
 "del_booking":"Delete booking", "wa_customer":"WhatsApp customer",
 "backup_sub":"Download a backup regularly. Data on free hosting can be erased when the app restarts.",
 "dl_csv":"⬇️ Download bookings (CSV / Excel)", "dl_zip":"⬇️ Download full backup (ZIP)",
 "restore_head":"Restore from backup", "restore_up":"Upload backup ZIP", "restore_btn":"Restore now",
 "restored":"Backup restored.", "restore_err":"Could not restore this file.",
 "pkg_default":"Mandap Package", "footer":"© Samadhan Mandap Decoration & Sound System · Koral",
},
"mr": {
 "title":"समाधान मंडप डेकोरेशन आणि साउंड सिस्टम", "loc":"कोराळ",
 "services":"लाइटिंग • फुलांची सजावट • मंडप • स्टेज", "tagline":"प्रत्येक सोहळा शाही बनवा",
 "call":"कॉल करा", "whatsapp":"WhatsApp", "wa_msg":"नमस्कार, मला मंडप डेकोरेशनबद्दल चौकशी करायची आहे.",
 "admin_panel":"ॲडमिन पॅनल", "pin":"ॲडमिन पिन", "pin_info":"पिन टाकल्यावर ॲडमिन फीचर्स उघडतील.",
 "pin_warn":"⚠️ तुम्ही डिफॉल्ट पिन (1234) वापरत आहात. बदलण्यासाठी Streamlit Secrets मध्ये ADMIN_PIN सेट करा.",
 "gallery":"🏛️ मंडप गॅलरी", "work":"📸 आमचे काम", "about":"ℹ️ आमच्याबद्दल",
 "designs":"आमच्या मंडप डिझाईन्स आणि पॅकेजेस", "search":"🔎 पॅकेज शोधा",
 "search_ph":"लग्न, हळद, स्टेज शोधा...", "no_pkg":"एकही पॅकेज सापडले नाही.",
 "book":"📅 या पॅकेजची बुकिंग करा", "cust":"ग्राहकाचे नाव", "mobile":"मोबाइल नंबर", "event_date":"कार्यक्रमाची तारीख",
 "location":"कार्यक्रमाचे ठिकाण / गाव", "note":"अतिरिक्त मागणी (ऐच्छिक)", "confirm":"बुकिंग पक्के करा",
 "err":"ग्राहकाचे नाव आणि १० अंकी मोबाइल नंबर टाका.",
 "thanks":"धन्यवाद! तुमची बुकिंग विनंती नोंदवली गेली आहे. आम्ही लवकरच संपर्क करू.",
 "work_head":"आमच्या कामाचे फोटो", "no_work":"अजून कामाचे फोटो नाहीत.",
 "about_head":"समाधान मंडप डेकोरेशन आणि साउंड सिस्टम बद्दल",
 "about_text":"आम्ही सुंदर मंडप, स्टेज, गेट, लाइटिंग, फुलांची सजावट आणि साउंड सिस्टम देऊन लग्न व खास कार्यक्रम संस्मरणीय बनवतो.",
 "loc_text":"**ठिकाण:** कोराळ, महाराष्ट्र", "map":"Google Maps वर पाहा",
 "about_enq":"चौकशीसाठी पॅकेज गॅलरीतून बुकिंग विनंती पाठवा.",
 "owner_dash":"🔐 मालक डॅशबोर्ड", "packages":"पॅकेजेस", "requests":"बुकिंग विनंत्या", "new_requests":"नवीन विनंत्या",
 "add_tab":"➕ पॅकेज जोडा", "manage_tab":"🖼️ पॅकेज व्यवस्थापन", "work_tab":"📸 कामाचे फोटो",
 "bookings_tab":"📋 बुकिंग्ज", "backup_tab":"💾 बॅकअप",
 "pkg_name":"पॅकेजचे नाव (English)", "pkg_name_mr":"पॅकेजचे नाव (मराठी)", "price":"किंमत (₹)",
 "desc":"वर्णन (English)", "desc_mr":"वर्णन (मराठी)", "upload":"पॅकेजचा फोटो अपलोड करा",
 "add_btn":"गॅलरीत जोडा", "enter_name":"कृपया पॅकेजचे नाव टाका.", "added":"पॅकेज जोडले.",
 "manage_sub":"माहिती बदला, फोटो बदला/काढा किंवा पॅकेज डिलीट करा", "empty":"एकही पॅकेज नाही. आधी जोडा.",
 "replace":"नवीन फोटो निवडा (ऐच्छिक)", "save":"बदल सेव्ह करा", "updated":"पॅकेज अपडेट केले.",
 "confirm_del":"मी कायमचे डिलीट करण्यास सहमत आहे", "del_pkg":"🗑️ पॅकेज डिलीट करा", "deleted":"पॅकेज डिलीट केले.",
 "del_photo":"🗑️ फक्त फोटो डिलीट करा", "photo_deleted":"फोटो डिलीट केला.",
 "work_add":"कामाचे फोटो जोडा", "work_files":"फोटो निवडा (अनेक निवडता येतात)", "work_cap":"कॅप्शन (ऐच्छिक)",
 "work_save":"फोटो अपलोड करा", "work_added":"फोटो अपलोड झाले.", "work_del":"🗑️ डिलीट", "work_deleted":"फोटो डिलीट केला.",
 "cust_req":"ग्राहकांच्या बुकिंग विनंत्या", "no_booking":"अजून एकही बुकिंग विनंती नाही.",
 "mobile_l":"मोबाइल", "event_l":"कार्यक्रम", "loc_l":"ठिकाण", "price_l":"पॅकेज किंमत", "status_l":"स्थिती",
 "New":"नवीन", "Confirmed":"पक्के", "note_l":"टीप", "mark_conf":"पक्के करा",
 "del_booking":"बुकिंग डिलीट करा", "wa_customer":"ग्राहकाला WhatsApp करा",
 "backup_sub":"नियमित बॅकअप डाउनलोड करा. मोफत होस्टिंगवर ॲप रीस्टार्ट झाल्यावर डेटा पुसला जाऊ शकतो.",
 "dl_csv":"⬇️ बुकिंग्ज डाउनलोड करा (CSV / Excel)", "dl_zip":"⬇️ पूर्ण बॅकअप डाउनलोड करा (ZIP)",
 "restore_head":"बॅकअपमधून परत आणा", "restore_up":"बॅकअप ZIP अपलोड करा", "restore_btn":"आता परत आणा",
 "restored":"बॅकअप परत आणला.", "restore_err":"ही फाइल परत आणता आली नाही.",
 "pkg_default":"मंडप पॅकेज", "footer":"© समाधान मंडप डेकोरेशन आणि साउंड सिस्टम · कोराळ",
},
}

with st.sidebar:
    lang_label = st.radio("🌐 भाषा / Language", ["मराठी", "English"], horizontal=True)
lang = "mr" if lang_label == "मराठी" else "en"
def t(k): return T[lang][k]

# ---------------- डेटा फंक्शन्स ----------------
def read_json(path, default):
    try:
        with open(path, "r", encoding="utf-8") as f: return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError, OSError): return default.copy()

def write_json(path, value):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f: json.dump(value, f, ensure_ascii=False, indent=2)
    os.replace(tmp, path)

def money(value): return f"₹ {int(value):,}"
def image_data(upload):
    if upload is None: return ""
    return f"data:{upload.type};base64," + base64.b64encode(upload.getvalue()).decode("ascii")

def flash(msg, icon="✅"): st.session_state["flash"] = (msg, icon)

def ptitle(item):
    if lang == "mr" and item.get("title_mr"): return item["title_mr"]
    return item.get("title", t("pkg_default"))
def pdesc(item):
    if lang == "mr" and item.get("desc_mr"): return item["desc_mr"]
    return item.get("desc", "")

catalog = read_json(CATALOG_FILE, DEFAULT_CATALOG)
bookings = read_json(BOOKINGS_FILE, [])
work = read_json(GALLERY_FILE, [])
def save_catalog(): write_json(CATALOG_FILE, catalog)
def save_bookings(): write_json(BOOKINGS_FILE, bookings)
def save_work(): write_json(GALLERY_FILE, work)

def bookings_csv():
    out = io.StringIO()
    w = csv.writer(out)
    w.writerow(["ID","Created","Customer","Mobile","Event date","Location","Package","Price","Status","Note"])
    for b in bookings:
        w.writerow([b.get("id",""), b.get("created",""), b.get("customer",""), b.get("mobile",""),
                    b.get("event_date",""), b.get("location",""), b.get("package",""),
                    b.get("price",0), b.get("status",""), b.get("note","")])
    return out.getvalue().encode("utf-8-sig")

def make_backup():
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("catalog.json", json.dumps(catalog, ensure_ascii=False, indent=2))
        z.writestr("bookings.json", json.dumps(bookings, ensure_ascii=False, indent=2))
        z.writestr("gallery.json", json.dumps(work, ensure_ascii=False, indent=2))
        for g in work:
            p = os.path.join(GALLERY_DIR, g.get("file", ""))
            if os.path.isfile(p): z.write(p, "gallery/" + g["file"])
    return buf.getvalue()

def restore_backup(data):
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        for n in z.namelist():
            if n in ("catalog.json", "bookings.json", "gallery.json"):
                raw = z.read(n)
                json.loads(raw.decode("utf-8"))
                with open(os.path.join(DATA_DIR, n), "wb") as f: f.write(raw)
            elif n.startswith("gallery/") and n.count("/") == 1 and not n.endswith("/") and ".." not in n:
                with open(os.path.join(GALLERY_DIR, os.path.basename(n)), "wb") as f: f.write(z.read(n))

# ---------------- लोगो आणि स्टाइल ----------------
logo_svg = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 180 180"><defs><linearGradient id="g"><stop stop-color="#f8df9a"/><stop offset="1" stop-color="#b88632"/></linearGradient></defs><rect x="5" y="5" width="170" height="170" rx="34" fill="#4b0715" stroke="url(#g)" stroke-width="5"/><path d="M42 68 L57 91 L90 43 L123 91 L138 68 L129 119 L51 119 Z" fill="url(#g)" stroke="#fff0c7" stroke-width="2"/><circle cx="42" cy="65" r="6" fill="#fff0c7"/><circle cx="90" cy="39" r="7" fill="#fff0c7"/><circle cx="138" cy="65" r="6" fill="#fff0c7"/><text x="90" y="145" text-anchor="middle" font-family="Georgia,serif" font-size="17" font-weight="bold" fill="#fff0c7">SAMADHAN</text></svg>'''
logo = base64.b64encode(logo_svg.encode()).decode()
st.markdown(f'<div style="text-align:center;padding:4px"><img src="data:image/svg+xml;base64,{logo}" width="100"/></div>', unsafe_allow_html=True)
st.markdown('''<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@600;700&family=Noto+Sans+Devanagari:wght@400;600;700&family=Noto+Serif+Devanagari:wght@600;700&display=swap');
.stApp{background:linear-gradient(180deg,#fffaf3,#fff 55%,#fffaf3)}
html,body,[class*="css"]{font-family:'DM Sans','Noto Sans Devanagari',sans-serif}
h1,h2,h3{color:#4b0715;font-family:'Playfair Display','Noto Serif Devanagari',serif}
.brand-title{text-align:center;color:#4b0715;font-family:'Playfair Display','Noto Serif Devanagari',serif;font-size:clamp(22px,3.6vw,38px);font-weight:700;letter-spacing:1px;line-height:1.3}
.brand-sub{text-align:center;color:#755c52;font-size:15px;margin-top:4px}
.cta{display:flex;justify-content:center;gap:10px;flex-wrap:wrap;margin:10px 0 6px}
.cta a{padding:9px 20px;border-radius:30px;color:#fff !important;text-decoration:none;font-weight:700;font-size:16px}
.cta a.call{background:#4b0715}
.cta a.wa{background:#25D366}
.gold-line{height:2px;background:linear-gradient(90deg,transparent,#c49a4a,transparent);margin:14px 0 24px}
.price{color:#167447;font-size:21px;font-weight:700;margin:8px 0}
section[data-testid="stSidebar"]{background:#fff8ed;border-right:1px solid #eadcc3}
div.stButton>button{border-radius:11px;font-weight:600}
footer{visibility:hidden}
</style>''', unsafe_allow_html=True)
wa_link = f"https://wa.me/{WA_NUMBER}?text={quote(t('wa_msg'))}"
st.markdown(f'''<div class="brand-title">{t("title")}</div>
<div class="brand-sub"><b>{t("loc")}</b></div>
<div class="cta"><a class="call" href="tel:{PHONE}">📞 {PHONE}</a><a class="wa" href="{wa_link}" target="_blank">💬 {t("whatsapp")}</a></div>
<div class="brand-sub">{t("services")}</div>
<div class="brand-sub"><i>{t("tagline")}</i></div>
<div class="gold-line"></div>''', unsafe_allow_html=True)

if "flash" in st.session_state:
    _m, _i = st.session_state.pop("flash")
    st.toast(_m, icon=_i)

# ---------------- साइडबार / ॲडमिन पिन ----------------
with st.sidebar:
    st.markdown(f"## 👑 {t('admin_panel')}")
    pin = st.text_input(t("pin"), type="password")
    try:
        admin_pin = str(st.secrets["ADMIN_PIN"])
    except Exception:
        admin_pin = os.environ.get("ADMIN_PIN", "1234")
    is_admin = bool(pin) and pin == admin_pin
    if not is_admin: st.info(t("pin_info"))
    st.caption(f"Samadhan Mandap · {PHONE}")

# ---------------- ग्राहकांसाठी टॅब्स ----------------
gallery_tab, work_tab_public, about_tab = st.tabs([t("gallery"), t("work"), t("about")])

with gallery_tab:
    st.subheader(t("designs"))
    search = st.text_input(t("search"), placeholder=t("search_ph"))
    s = search.lower()
    visible = [p for p in catalog if s in (p.get("title","") + " " + p.get("title_mr","") + " " + p.get("desc","") + " " + p.get("desc_mr","")).lower()]
    if not visible: st.info(t("no_pkg"))
    cols = st.columns(3)
    for i, item in enumerate(visible):
        with cols[i % 3]:
            with st.container(border=True):
                if item.get("image"):
                    st.image(item["image"], use_container_width=True)
                else:
                    st.markdown('<div style="height:185px;border-radius:12px;background:linear-gradient(135deg,#4b0715,#8c2638);display:flex;align-items:center;justify-content:center;color:#f5dca7;font-size:48px">♛</div>', unsafe_allow_html=True)
                st.markdown(f"### {escape(ptitle(item))}")
                st.caption(pdesc(item))
                st.markdown(f'<div class="price">{money(item.get("price",0))}</div>', unsafe_allow_html=True)
                with st.expander(t("book")):
                    with st.form(f"book_{item['id']}"):
                        customer = st.text_input(t("cust"))
                        mobile = st.text_input(t("mobile"), max_chars=10)
                        event_date = st.date_input(t("event_date"), min_value=date.today())
                        location = st.text_input(t("location"))
                        note = st.text_area(t("note"))
                        submitted = st.form_submit_button(t("confirm"), use_container_width=True)
                    if submitted:
                        if not customer.strip() or len(mobile.strip()) != 10 or not mobile.strip().isdigit():
                            st.error(t("err"))
                        else:
                            bookings.append({"id":str(uuid.uuid4())[:8],"created":str(date.today()),"customer":customer.strip(),"mobile":mobile.strip(),"event_date":str(event_date),"location":location.strip(),"note":note.strip(),"package":item.get("title",""),"price":int(item.get("price",0)),"status":"New"})
                            save_bookings(); flash(t("thanks")); st.rerun()

with work_tab_public:
    st.subheader(t("work_head"))
    if not work: st.info(t("no_work"))
    wcols = st.columns(3)
    for i, g in enumerate(work):
        p = os.path.join(GALLERY_DIR, g.get("file", ""))
        if os.path.isfile(p):
            with wcols[i % 3]:
                st.image(p, use_container_width=True, caption=g.get("caption") or None)

with about_tab:
    st.subheader(t("about_head"))
    st.write(t("about_text"))
    st.markdown(t("loc_text"))
    st.markdown(f"📍 [{t('map')}]({MAP_URL})")
    st.markdown(f"📞 [{PHONE}](tel:{PHONE})  ·  💬 [{t('whatsapp')}]({wa_link})")
    st.markdown(t("about_enq"))

# ---------------- ॲडमिन डॅशबोर्ड ----------------
if is_admin:
    st.markdown('<div class="gold-line"></div>', unsafe_allow_html=True)
    st.header(t("owner_dash"))
    if admin_pin == "1234": st.warning(t("pin_warn"))
    a,b,c = st.columns(3)
    a.metric(t("packages"), len(catalog)); b.metric(t("requests"), len(bookings)); c.metric(t("new_requests"), sum(x.get("status")=="New" for x in bookings))
    add_tab, manage_tab, work_admin_tab, booking_tab, backup_tab = st.tabs([t("add_tab"), t("manage_tab"), t("work_tab"), t("bookings_tab"), t("backup_tab")])

    with add_tab:
        with st.form("add_package", clear_on_submit=True):
            title = st.text_input(t("pkg_name"))
            title_mr = st.text_input(t("pkg_name_mr"))
            price = st.number_input(t("price"), min_value=0, step=1000, value=30000)
            desc = st.text_input(t("desc"))
            desc_mr = st.text_input(t("desc_mr"))
            photo = st.file_uploader(t("upload"), type=["jpg","jpeg","png","webp"])
            add = st.form_submit_button(t("add_btn"), use_container_width=True)
        if add:
            if not title.strip() and not title_mr.strip(): st.error(t("enter_name"))
            else:
                catalog.append({"id":str(uuid.uuid4())[:8],"title":title.strip() or title_mr.strip(),"title_mr":title_mr.strip(),"price":int(price),"desc":desc.strip(),"desc_mr":desc_mr.strip(),"image":image_data(photo)})
                save_catalog(); flash(t("added")); st.rerun()

    with manage_tab:
        st.subheader(t("manage_sub"))
        if not catalog: st.info(t("empty"))
        for item in list(catalog):
            with st.expander("✏️ " + ptitle(item)):
                if item.get("image"):
                    st.image(item["image"], width=260)
                    if st.button(t("del_photo"), key="delphoto_"+item["id"]):
                        item["image"] = ""
                        save_catalog(); flash(t("photo_deleted"), "🗑️"); st.rerun()
                with st.form(f"edit_{item['id']}"):
                    new_title = st.text_input(t("pkg_name"), value=item.get("title",""))
                    new_title_mr = st.text_input(t("pkg_name_mr"), value=item.get("title_mr",""))
                    new_price = st.number_input(t("price"), min_value=0, step=1000, value=int(item.get("price",0)))
                    new_desc = st.text_input(t("desc"), value=item.get("desc",""))
                    new_desc_mr = st.text_input(t("desc_mr"), value=item.get("desc_mr",""))
                    replacement = st.file_uploader(t("replace"), type=["jpg","jpeg","png","webp"], key="photo_"+item["id"])
                    save = st.form_submit_button(t("save"))
                if save:
                    item["title"] = new_title.strip() or item.get("title", t("pkg_default"))
                    item["title_mr"] = new_title_mr.strip()
                    item["price"] = int(new_price)
                    item["desc"] = new_desc.strip(); item["desc_mr"] = new_desc_mr.strip()
                    if replacement is not None: item["image"] = image_data(replacement)
                    save_catalog(); flash(t("updated")); st.rerun()
                confirm_delete = st.checkbox(t("confirm_del"), key="delcheck_"+item["id"])
                if st.button(t("del_pkg"), key="delete_"+item["id"], disabled=not confirm_delete):
                    catalog[:] = [x for x in catalog if x["id"] != item["id"]]
                    save_catalog(); flash(t("deleted"), "🗑️"); st.rerun()

    with work_admin_tab:
        st.subheader(t("work_add"))
        with st.form("add_work", clear_on_submit=True):
            files = st.file_uploader(t("work_files"), type=["jpg","jpeg","png","webp"], accept_multiple_files=True)
            caption = st.text_input(t("work_cap"))
            upl = st.form_submit_button(t("work_save"), use_container_width=True)
        if upl and files:
            for f in files:
                ext = os.path.splitext(f.name)[1].lower() or ".jpg"
                fname = str(uuid.uuid4())[:10] + ext
                with open(os.path.join(GALLERY_DIR, fname), "wb") as out: out.write(f.getvalue())
                work.append({"id":str(uuid.uuid4())[:8], "file":fname, "caption":caption.strip()})
            save_work(); flash(t("work_added")); st.rerun()
        acols = st.columns(3)
        for i, g in enumerate(list(work)):
            p = os.path.join(GALLERY_DIR, g.get("file", ""))
            with acols[i % 3]:
                with st.container(border=True):
                    if os.path.isfile(p): st.image(p, use_container_width=True, caption=g.get("caption") or None)
                    if st.button(t("work_del"), key="delwork_"+g["id"]):
                        try: os.remove(p)
                        except OSError: pass
                        work[:] = [x for x in work if x["id"] != g["id"]]
                        save_work(); flash(t("work_deleted"), "🗑️"); st.rerun()

    with booking_tab:
        st.subheader(t("cust_req"))
        if not bookings: st.info(t("no_booking"))
        for booking in reversed(bookings):
            with st.container(border=True):
                st.markdown(f"**{escape(booking.get('customer',''))}** · {escape(booking.get('package',''))}")
                st.write(f"{t('mobile_l')}: {booking.get('mobile','')} | {t('event_l')}: {booking.get('event_date','')} | {t('loc_l')}: {escape(booking.get('location',''))}")
                st.write(f"{t('price_l')}: {money(booking.get('price',0))} | {t('status_l')}: {t(booking.get('status','New'))}")
                if booking.get("note"): st.caption(f"{t('note_l')}: " + booking["note"])
                st.markdown(f"[💬 {t('wa_customer')}](https://wa.me/91{booking.get('mobile','')})")
                x,y = st.columns(2)
                with x:
                    if st.button(t("mark_conf"), key="ok_"+booking["id"]): booking["status"]="Confirmed"; save_bookings(); st.rerun()
                with y:
                    if st.button(t("del_booking"), key="remove_"+booking["id"]): bookings[:] = [z for z in bookings if z["id"] != booking["id"]]; save_bookings(); st.rerun()

    with backup_tab:
        st.info(t("backup_sub"))
        st.download_button(t("dl_csv"), data=bookings_csv(), file_name="bookings.csv", mime="text/csv", use_container_width=True)
        st.download_button(t("dl_zip"), data=make_backup(), file_name="samadhan_backup.zip", mime="application/zip", use_container_width=True)
        st.divider()
        st.subheader(t("restore_head"))
        zup = st.file_uploader(t("restore_up"), type=["zip"], key="restore_zip")
        if zup is not None and st.button(t("restore_btn")):
            try:
                restore_backup(zup.getvalue())
                flash(t("restored")); st.rerun()
            except Exception:
                st.error(t("restore_err"))

st.markdown(f'<div class="gold-line"></div><p style="text-align:center;color:#806c62;font-size:12px">{t("footer")}</p>', unsafe_allow_html=True)
