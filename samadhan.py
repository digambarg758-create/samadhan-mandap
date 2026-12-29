import streamlit as st
import json
import os

st.set_page_config(page_title="Samadhan Mandap Decoration Koral", layout="wide")

if not os.path.exists("mandap_photos"):
    os.makedirs("mandap_photos")

DATA_FILE = "catalog.json"

def load_catalog():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return [
        {"title": "Royal Wedding Mandap", "price": 50000, "desc": "Stage + Gate + Flower Decoration", "img": None},
        {"title": "Haldi & Mehndi Setup", "price": 25000, "desc": "Yellow Theme + Jhula + Backdrop", "img": None},
        {"title": "VIP Reception Stage", "price": 75000, "desc": "LED Wall + Royal Sofa + Lighting", "img": None},
    ]

def save_catalog(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f)

catalog = load_catalog()

# --- हेडर ---
st.markdown("<h1 style='text-align: center; color: #b30000;'>SAMADHAN MANDAP DECORATION KORAL</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center; font-size: 18px;'>Sarva Shubh Karyasathi Aakarshak Mandap, Stage & Flower Decoration</p>", unsafe_allow_html=True)
st.divider()

# --- Admin Panel (फक्त मालकासाठी - PIN: 1234) ---
with st.sidebar:
    st.header("Admin Panel")
    pin = st.text_input("Admin PIN Taka", type="password")
    
    if pin == "1234":
        st.subheader("1. Navin Photo & Price Joda")
        new_title = st.text_input("Mandap Package Naav")
        new_price = st.number_input("Kimmat (Rs)", min_value=1000, step=1000, value=30000)
        new_desc = st.text_input("Mahiti (ud. Stage + Lighting)")
        uploaded_file = st.file_uploader("Mandap Photo Nivada", type=["jpg", "jpeg", "png"])
        
        if st.button("Gallery Madhe Joda"):
            if new_title and uploaded_file:
                file_path = os.path.join("mandap_photos", uploaded_file.name)
                with open(file_path, "wb") as f:
                    f.write(uploaded_file.getbuffer())
                
                catalog.append({
                    "title": new_title,
                    "price": new_price,
                    "desc": new_desc if new_desc else "Complete Mandap Setup",
                    "img": file_path
                })
                save_catalog(catalog)
                st.success("Photo ani Price add zali!")
                st.rerun()
            else:
                st.warning("Naav ani photo donhi nivada.")

        st.divider()
        st.subheader("2. Aalele Bookings")
        if os.path.exists("web_bookings.txt"):
            with open("web_bookings.txt", "r") as bf:
                st.text_area("Bookings List", bf.read(), height=200)
        else:
            st.info("Ajun booking nahi.")

# --- मुख्य गॅलरी ---
st.subheader("Amche Mandap Designs & Packages")
cols = st.columns(3)

for idx, item in enumerate(catalog):
    with cols[idx % 3]:
        with st.container(border=True):
            if item["img"] and os.path.exists(item["img"]):
                st.image(item["img"], use_container_width=True)
            else:
                st.info("Photo Upload Kara (Admin Panel madhun)")
            
            st.markdown(f"### {item['title']}")
            st.caption(item.get("desc", ""))
            st.markdown(f"<h4 style='color: green;'>Price: ₹ {item['price']:,}</h4>", unsafe_allow_html=True)
            
            with st.expander("Book Kara"):
                c_name = st.text_input("Grahakache Naav", key=f"name_{idx}")
                c_mob = st.text_input("Mobile Number", key=f"mob_{idx}")
                c_date = st.date_input("Karyakram Tarikh", key=f"date_{idx}")
                
                if st.button("Confirm Booking", key=f"btn_{idx}"):
                    if c_name and c_mob:
                        with open("web_bookings.txt", "a") as bf:
                            bf.write(f"Date: {c_date} | Name: {c_name} | Mobile: {c_mob} | Package: {item['title']} | Rs.{item['price']}\n")
                        st.success(f"Dhanyavad {c_name}! Tumche booking nondavle gele ahe.")
                    else:
                        st.error("Naav ani Mobile number bhara.")
