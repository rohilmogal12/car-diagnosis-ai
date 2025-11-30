import streamlit as st
import requests
import os
from dotenv import load_dotenv
load_dotenv()

API_HOST = os.getenv("API_HOST", "http://localhost:8000")

st.set_page_config(page_title="Car Fault Diagnosis Assistant", layout="centered")
st.title("Car Fault Diagnosis Assistant")

with st.form("diag"):
    st.markdown("Describe the symptoms (e.g. 'loud grinding sound when braking, car pulls left', or 'engine temperature rising and steam').")
    text = st.text_area("Symptoms", height=140)
    make = st.text_input("Car make (optional)")
    model = st.text_input("Car model (optional)")
    year_input = st.text_input("Year (optional)")
    year = int(year_input) if year_input.isdigit() else None
    submitted = st.form_submit_button("Diagnose")

if submitted:
    if not text.strip():
        st.error("Write symptoms before diagnosing.")
    else:
        with st.spinner("Analyzing symptoms and generating diagnosis... This may take 30-120 seconds, especially on first request."):
            try:
                payload = {"text": text, "car_make": make or None, "car_model": model or None, "year": year if year and year>0 else None}
                r = requests.post(API_HOST + "/diagnose", json=payload, timeout=180)
                if r.status_code != 200:
                    st.error(f"API error {r.status_code}: {r.text}")
                else:
                    data = r.json()
                    st.subheader("Summary")
                    st.write(f"**Overall severity:** {data['overall_severity']}")
                    st.write(f"**Overall safety:** {data['overall_safety']}")
                    st.write("**Extracted symptoms / keywords:**", ", ".join(data.get("extracted_symptoms", [])))
                    st.subheader("Matched issues")
                    for mi in data.get("matched_issues", []):
                        st.markdown(f"**{mi['title']}** — confidence: {mi['confidence']}")
                        st.write(f"Severity: {mi['severity']}, Safe to drive: {mi['safe_to_drive']}")
                        st.write(f"Estimated repair (EUR): {mi['estimated_repair_eur']}")
                        if mi.get("notes"):
                            st.write("Notes:", mi.get("notes"))
                    if data.get("llm_explanation"):
                        st.subheader("Explanation from assistant")
                        st.write(data["llm_explanation"])
            except Exception as e:
                st.error("Failed to call API: " + str(e))
