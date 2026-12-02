import os
import requests
import streamlit as st

API_URL = "http://127.0.0.1:8000"

st.set_page_config(page_title="AI Wardrobe Stylist", layout="wide")
st.title("AI Wardrobe Scanner & Stylist")

# --- Section 1: Scan & Upload ---
st.header("1. Scan a Dress or Clothing Item")
uploaded_file = st.file_uploader(
    "Upload a photo of a clothing item",
    type=["jpg", "jpeg", "png", "webp"],
)

if uploaded_file is not None:
    st.image(uploaded_file, caption="Selected photo", width=220)
    if st.button("Scan & Add to Wardrobe"):
        with st.spinner("Removing background and analyzing with Gemini..."):
            try:
                files = {
                    "file": (
                        uploaded_file.name,
                        uploaded_file.getvalue(),
                        uploaded_file.type or "image/png",
                    )
                }
                res = requests.post(f"{API_URL}/upload/", files=files, timeout=120)
                if res.status_code == 200:
                    item = res.json()["item"]
                    st.success(
                        f"Added {item['primary_color']} {item['category']} ({item['formality']})"
                    )
                    st.rerun()
                else:
                    st.error(f"Upload failed ({res.status_code}): {res.text}")
            except requests.exceptions.ConnectionError:
                st.error(
                    "Could not connect to the FastAPI backend. Start uvicorn on port 8000 first."
                )

# --- Section 2: Digital Closet ---
st.header("2. Your Digital Closet")
try:
    wardrobe_res = requests.get(f"{API_URL}/wardrobe/", timeout=30)
    wardrobe = wardrobe_res.json() if wardrobe_res.status_code == 200 else []
except requests.exceptions.ConnectionError:
    wardrobe = []
    st.warning("Backend offline—start `uvicorn backend.main:app --reload` to load your closet.")

if wardrobe:
    cols = st.columns(4)
    for idx, item in enumerate(wardrobe):
        with cols[idx % 4]:
            img_path = item.get("image_path", "")
            if img_path and os.path.exists(img_path):
                st.image(img_path, use_container_width=True)
            st.markdown(
                f"**{item['primary_color']} {item['category']}**  \n"
                f"*{item['pattern']} • {item['formality']}*"
            )
            st.caption(item.get("description", ""))
else:
    st.info("Your wardrobe is empty. Scan and add clothing items above.")

# --- Section 3: Match & Improvise ---
st.header("3. Outfit Matcher & Improvisation")
occasion = st.selectbox(
    "Choose an occasion",
    ["Casual Day Out", "Office / Work", "Evening Party", "Festive / Wedding"],
)

if st.button("Generate Outfits & Styling Tips"):
    with st.spinner("Matching your clothes and building improvisation ideas..."):
        try:
            res = requests.post(
                f"{API_URL}/match/",
                data={"occasion": occasion},
                timeout=120,
            )
            if res.status_code == 200:
                st.markdown(res.json()["recommendations"])
            else:
                st.error(f"Matching failed ({res.status_code}): {res.text}")
        except requests.exceptions.ConnectionError:
            st.error("Could not connect to the FastAPI backend.")