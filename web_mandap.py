import streamlit as st
import json, os, base64, uuid
from datetime import date
from html import escape

st.set_page_config(page_title="Royal Samadhan Mandap | Koral", page_icon="👑", layout="wide")
DATA_DIR = "data"
os.makedirs(DATA_DIR, exist_ok=True)
CATALOG_FILE = os.path.join(DATA_DIR, "catalog.json")
BOOKINGS_FILE = os.path.join(DATA_DIR, "bookings.json")
DEFAULT_CATALOG = [
    {"id":"royal-wedding", "title":"Royal Wedding Mandap", "price":50000, "desc":"Stage • Gate • Premium Flower Decoration", "image":""},
    {"id":"haldi-mehndi", "title":"Haldi & Mehndi Setup", "price":25000, "desc":"Yellow Theme • Jhula • Floral Backdrop", "image":""},
    {"id":"vip-reception", "title":"VIP Reception Stage", "price":75000, "desc":"LED Wall • Royal Sofa • Grand Lighting", "image":""},
]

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

catalog = read_json(CATALOG_FILE, DEFAULT_CATALOG)
bookings = read_json(BOOKINGS_FILE, [])
def save_catalog(): write_json(CATALOG_FILE, catalog)
def save_bookings(): write_json(BOOKINGS_FILE, bookings)

# Royal emblem is embedded in the app, so no separate logo file is required.
logo_svg = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 180 180"><defs><linearGradient id="g"><stop stop-color="#f8df9a"/><stop offset="1" stop-color="#b88632"/></linearGradient></defs><rect x="5" y="5" width="170" height="170" rx="34" fill="#4b0715" stroke="url(#g)" stroke-width="5"/><path d="M42 68 L57 91 L90 43 L123 91 L138 68 L129 119 L51 119 Z" fill="url(#g)" stroke="#fff0c7" stroke-width="2"/><circle cx="42" cy="65" r="6" fill="#fff0c7"/><circle cx="90" cy="39" r="7" fill="#fff0c7"/><circle cx="138" cy="65" r="6" fill="#fff0c7"/><text x="90" y="145" text-anchor="middle" font-family="Georgia,serif" font-size="17" font-weight="bold" fill="#fff0c7">SAMADHAN</text></svg>'''
logo = base64.b64encode(logo_svg.encode()).decode()
st.markdown(f'<div style="text-align:center;padding:4px"><img src="data:image/svg+xml;base64,{logo}" width="100"/></div>', unsafe_allow_html=True)
st.markdown('''<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@600;700&display=swap');
.stApp{background:linear-gradient(180deg,#fffaf3,#fff 55%,#fffaf3)}
html,body,[class*="css"]{font-family:'DM Sans',sans-serif}
h1,h2,h3{color:#4b0715;font-family:'Playfair Display',serif}
.brand-title{text-align:center;color:#4b0715;font-family:'Playfair Display',serif;font-size:clamp(27px,4vw,43px);font-weight:700;letter-spacing:1px}
.brand-sub{text-align:center;color:#755c52;font-size:14px}
.gold-line{height:2px;background:linear-gradient(90deg,transparent,#c49a4a,transparent);margin:14px 0 24px}
.price{color:#167447;font-size:21px;font-weight:700;margin:8px 0}
section[data-testid="stSidebar"]{background:#fff8ed;border-right:1px solid #eadcc3}
div.stButton>button{border-radius:11px;font-weight:600}
footer{visibility:hidden}
</style>''', unsafe_allow_html=True)
st.markdown('<div class="brand-title">ROYAL SAMADHAN MANDAP</div><div class="brand-sub">KORAL · Wedding Mandap, Stage & Flower Decoration</div><div class="brand-sub">Make Every Celebration Royal</div><div class="gold-line"></div>', unsafe_allow_html=True)

with st.sidebar:
    st.markdown("## 👑 Admin Panel")
    pin = st.text_input("Admin PIN", type="password")
    admin_pin = str(st.secrets.get("ADMIN_PIN", os.environ.get("ADMIN_PIN", "1234")))
    is_admin = bool(pin) and pin == admin_pin
    if not is_admin: st.info("Admin features unlock after entering the PIN.")
    st.caption("Royal Samadhan Mandap · Koral")

gallery_tab, about_tab = st.tabs(["🏛️ Mandap Gallery", "ℹ️ About"])
with gallery_tab:
    st.subheader("Our Mandap Designs & Packages")
    search = st.text_input("🔎 Search packages", placeholder="Search wedding, haldi, stage...")
    visible = [p for p in catalog if search.lower() in (p.get("title","") + " " + p.get("desc","")).lower()]
    if not visible: st.info("No packages found.")
    cols = st.columns(3)
    for i, item in enumerate(visible):
        with cols[i % 3]:
            with st.container(border=True):
                if item.get("image"):
                    st.image(item["image"], use_container_width=True)
                else:
                    st.markdown('<div style="height:185px;border-radius:12px;background:linear-gradient(135deg,#4b0715,#8c2638);display:flex;align-items:center;justify-content:center;color:#f5dca7;font-size:48px">♛</div>', unsafe_allow_html=True)
                st.markdown(f"### {escape(item.get('title','Mandap Package'))}")
                st.caption(item.get("desc", ""))
                st.markdown(f'<div class="price">{money(item.get("price",0))}</div>', unsafe_allow_html=True)
                with st.expander("📅 Book this package"):
                    with st.form(f"book_{item['id']}"):
                        customer = st.text_input("Customer name")
                        mobile = st.text_input("Mobile number", max_chars=10)
                        event_date = st.date_input("Event date", min_value=date.today())
                        location = st.text_input("Event location / village")
                        note = st.text_area("Additional requirements (optional)")
                        submitted = st.form_submit_button("Confirm Booking", use_container_width=True)
                    if submitted:
                        if not customer.strip() or len(mobile.strip()) != 10 or not mobile.strip().isdigit():
                            st.error("Enter customer name and a valid 10-digit mobile number.")
                        else:
                            bookings.append({"id":str(uuid.uuid4())[:8],"created":str(date.today()),"customer":customer.strip(),"mobile":mobile.strip(),"event_date":str(event_date),"location":location.strip(),"note":note.strip(),"package":item["title"],"price":int(item.get("price",0)),"status":"New"})
                            save_bookings(); st.success("Thank you! Your booking request has been recorded."); st.rerun()
with about_tab:
    st.subheader("About Samadhan Mandap Decoration")
    st.write("We make weddings and special occasions memorable with beautiful mandap, stage, gate, lighting and flower decoration.")
    st.markdown("**Location:** Koral, Maharashtra")
    st.markdown("Please submit a booking request from the package gallery for enquiries.")

if is_admin:
    st.markdown('<div class="gold-line"></div>', unsafe_allow_html=True)
    st.header("🔐 Owner Dashboard")
    a,b,c = st.columns(3)
    a.metric("Packages", len(catalog)); b.metric("Booking requests", len(bookings)); c.metric("New requests", sum(x.get("status")=="New" for x in bookings))
    add_tab, manage_tab, booking_tab = st.tabs(["➕ Add package", "🖼️ Manage gallery", "📋 Bookings"])
    with add_tab:
        with st.form("add_package", clear_on_submit=True):
            title = st.text_input("Package name")
            price = st.number_input("Price (₹)", min_value=0, step=1000, value=30000)
            desc = st.text_input("Description")
            photo = st.file_uploader("Upload package photo", type=["jpg","jpeg","png","webp"])
            add = st.form_submit_button("Add to gallery", use_container_width=True)
        if add:
            if not title.strip(): st.error("Please enter a package name.")
            else:
                catalog.append({"id":str(uuid.uuid4())[:8],"title":title.strip(),"price":int(price),"desc":desc.strip(),"image":image_data(photo)})
                save_catalog(); st.success("Package added."); st.rerun()
    with manage_tab:
        st.subheader("Edit details, replace photo or delete a package")
        if not catalog: st.info("Gallery is empty. Add a package above.")
        for item in list(catalog):
            with st.expander("✏️ " + item.get("title","Package")):
                if item.get("image"): st.image(item["image"], width=260)
                with st.form(f"edit_{item['id']}"):
                    new_title = st.text_input("Package name", value=item.get("title",""))
                    new_price = st.number_input("Price (₹)", min_value=0, step=1000, value=int(item.get("price",0)))
                    new_desc = st.text_input("Description", value=item.get("desc",""))
                    replacement = st.file_uploader("Choose replacement photo (optional)", type=["jpg","jpeg","png","webp"], key="photo_"+item["id"])
                    save = st.form_submit_button("Save changes")
                if save:
                    item["title"] = new_title.strip() or item.get("title","Package"); item["price"] = int(new_price); item["desc"] = new_desc.strip()
                    if replacement is not None: item["image"] = image_data(replacement)
                    save_catalog(); st.success("Package updated."); st.rerun()
                confirm_delete = st.checkbox("I confirm permanent deletion", key="delcheck_"+item["id"])
                if st.button("🗑️ Delete package", key="delete_"+item["id"], disabled=not confirm_delete):
                    catalog[:] = [x for x in catalog if x["id"] != item["id"]]
                    save_catalog(); st.success("Package deleted."); st.rerun()
    with booking_tab:
        st.subheader("Customer booking requests")
        if not bookings: st.info("No booking requests yet.")
        for booking in reversed(bookings):
            with st.container(border=True):
                st.markdown(f"**{escape(booking.get('customer',''))}** · {escape(booking.get('package',''))}")
                st.write(f"Mobile: {booking.get('mobile','')} | Event: {booking.get('event_date','')} | Location: {escape(booking.get('location',''))}")
                st.write(f"Package price: {money(booking.get('price',0))} | Status: {booking.get('status','New')}")
                if booking.get("note"): st.caption("Note: " + booking["note"])
                x,y = st.columns(2)
                with x:
                    if st.button("Mark confirmed", key="ok_"+booking["id"]): booking["status"]="Confirmed"; save_bookings(); st.rerun()
                with y:
                    if st.button("Delete booking", key="remove_"+booking["id"]): bookings[:] = [z for z in bookings if z["id"] != booking["id"]]; save_bookings(); st.rerun()

st.markdown('<div class="gold-line"></div><p style="text-align:center;color:#806c62;font-size:12px">© Royal Samadhan Mandap · Koral</p>', unsafe_allow_html=True)
