import streamlit as st
from image_scrub import inspect_and_scrub_image
from pdf_scrub import inspect_and_scrub_pdf

st.set_page_config(page_title="CloakShare", page_icon="C", layout="centered")
st.title("CloakShare")
st.subheader("Hidden Privacy & GPS Leak Scrubber")
st.write("Upload a photo or PDF to see what hidden data it leaks before you share it.")

uploaded = st.file_uploader("Upload Photo (JPG/PNG) or PDF", type=["jpg", "jpeg", "png", "pdf"])

if uploaded is not None:
    file_bytes = uploaded.read()
    is_pdf = uploaded.name.lower().endswith(".pdf")

    if is_pdf:
        leaks, risk, clean_bytes = inspect_and_scrub_pdf(file_bytes)
        mime = "application/pdf"
    else:
        leaks, risk, clean_bytes = inspect_and_scrub_image(file_bytes, uploaded.name)
        mime = "image/png" if uploaded.name.lower().endswith(".png") else "image/jpeg"

    if risk == "HIGH":
        st.error("HIGH RISK — Exact GPS location exposed!")
    elif risk == "MEDIUM":
        st.warning("MEDIUM RISK — Device or author metadata found.")
    else:
        st.success("SAFE — No hidden leaks found.")

    if leaks:
        for k, v in leaks.items():
            st.write(f"- **{k}:** `{v}`")
        if "GPS Location" in leaks:
            lat, lon = [float(x.strip()) for x in leaks["GPS Location"].split(",")]
            st.map({"lat": [lat], "lon": [lon]})

    st.download_button("Download Safe File", clean_bytes, f"clean_{uploaded.name}", mime)