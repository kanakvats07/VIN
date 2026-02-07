import streamlit as st
import numpy as np
import cv2
from PIL import Image
from pyzbar.pyzbar import decode
import easyocr
import re

# -----------------------------------
# Page config
# -----------------------------------
st.set_page_config(page_title="VIN Barcode Reader", layout="wide")
st.title("🚗 VIN & Barcode Extraction")

st.write("Upload a vehicle door / VIN sticker image.")


# -----------------------------------
# Load OCR model (first run will download)
# -----------------------------------
@st.cache_resource
def load_reader():
    return easyocr.Reader(['en'], gpu=False)

reader = load_reader()


# -----------------------------------
# Image preprocessing
# -----------------------------------
def preprocess(img):
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    gray = cv2.bilateralFilter(gray, 11, 17, 17)
    return gray


# -----------------------------------
# Barcode read
# -----------------------------------
def read_barcode(img):
    codes = decode(img)
    for c in codes:
        try:
            return c.data.decode("utf-8"), c.type
        except:
            pass
    return None, None


# -----------------------------------
# VIN finder
# -----------------------------------
def find_vin(text):
    pattern = r"\b[A-HJ-NPR-Z0-9]{17}\b"
    matches = re.findall(pattern, text)
    return matches[0] if matches else None


# -----------------------------------
# Upload
# -----------------------------------
uploaded = st.file_uploader("Upload Image", type=["jpg", "jpeg", "png"])


if uploaded:
    image = Image.open(uploaded)
    img = np.array(image)

    st.image(image, caption="Uploaded Image", use_column_width=True)

    st.divider()

    processed = preprocess(img)

    col1, col2 = st.columns(2)

    # -----------------------------------
    # Barcode section
    # -----------------------------------
    with col1:
        st.subheader("📦 Barcode")

        barcode_value, barcode_type = read_barcode(processed)

        if barcode_value:
            st.success(f"Value: {barcode_value}")
            st.write(f"Type: {barcode_type}")
        else:
            st.error("No barcode detected")

    # -----------------------------------
    # OCR section
    # -----------------------------------
    with col2:
        st.subheader("🔤 OCR")

        results = reader.readtext(processed)
        text = " ".join([r[1] for r in results])

        st.write("Detected text:")
        st.code(text)

        vin_text = find_vin(text)

        if vin_text:
            st.success(f"VIN: {vin_text}")
        else:
            st.error("VIN not found")

    # -----------------------------------
    # Validation
    # -----------------------------------
    st.divider()
    st.subheader("🔎 Comparison")

    if barcode_value and vin_text:
        if barcode_value == vin_text:
            st.success("✅ MATCH – Barcode equals VIN")
            st.balloons()
        else:
            st.error("❌ MISMATCH – check manually")
    else:
        st.warning("⚠ Not enough data to compare")
