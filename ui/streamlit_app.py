import os
import html
import re

import streamlit as st
import requests
from dotenv import load_dotenv

load_dotenv()

API_HOST = os.getenv("API_HOST", "http://localhost:8000")

st.set_page_config(
    page_title="MotorSage AI — Fault Diagnosis",
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Styling
# ---------------------------------------------------------------------------
CSS = """
<style>
.motorsage-hero {
    background: linear-gradient(135deg, #1f2a44 0%, #2c3e6b 45%, #e74c3c 120%);
    color: #ffffff;
    padding: 2.2rem 2.4rem;
    border-radius: 18px;
    margin-bottom: 1.2rem;
    box-shadow: 0 10px 30px rgba(28, 40, 64, 0.25);
}
.motorsage-hero h1 {
    font-size: 2.4rem;
    margin: 0 0 0.4rem 0;
    color: #ffffff;
    letter-spacing: 0.5px;
}
.motorsage-hero p {
    margin: 0;
    color: #dbe2f0;
    font-size: 1.05rem;
}
.motorsage-hero .chip {
    display: inline-block;
    background: rgba(255, 255, 255, 0.14);
    border: 1px solid rgba(255, 255, 255, 0.25);
    border-radius: 999px;
    padding: 0.15rem 0.7rem;
    margin-top: 0.8rem;
    margin-right: 0.4rem;
    font-size: 0.85rem;
    color: #f0f3fb;
}

.badge {
    display: inline-block;
    padding: 0.18rem 0.65rem;
    border-radius: 999px;
    font-size: 0.8rem;
    font-weight: 600;
    margin-right: 0.35rem;
    vertical-align: middle;
}
.badge-red    { background: #fdecea; color: #c0392b; border: 1px solid #f5c6c0; }
.badge-orange { background: #fef5e7; color: #b9770e; border: 1px solid #f5d9a8; }
.badge-green  { background: #eafaf1; color: #1e8449; border: 1px solid #bfe8cf; }
.badge-blue   { background: #eaf2fd; color: #21618c; border: 1px solid #c4ddf5; }
.badge-gray   { background: #f2f3f5; color: #566573; border: 1px solid #dde1e6; }

.issue-card {
    background: #ffffff;
    border: 1px solid #e6e9ef;
    border-left: 5px solid #e74c3c;
    border-radius: 12px;
    padding: 1rem 1.2rem;
    margin-bottom: 0.9rem;
    box-shadow: 0 3px 12px rgba(30, 40, 60, 0.06);
}
.issue-card.moderate { border-left-color: #f39c12; }
.issue-card.low      { border-left-color: #2ecc71; }
.issue-card .issue-title {
    font-size: 1.1rem;
    font-weight: 700;
    color: #1f2a44;
    margin-bottom: 0.35rem;
}
.issue-card .issue-meta {
    font-size: 0.85rem;
    color: #7f8c9b;
    margin-bottom: 0.5rem;
}
.issue-card .issue-notes {
    font-size: 0.95rem;
    color: #34414f;
}

.llm-box {
    background: #f7f9fc;
    border-left: 5px solid #2c3e6b;
    border-radius: 10px;
    padding: 1rem 1.2rem;
    margin: 0.4rem 0 1rem 0;
    color: #2c3e50;
    line-height: 1.55;
    white-space: pre-line;
}

.motorsage-footer {
    text-align: center;
    color: #9aa5b1;
    font-size: 0.85rem;
    margin-top: 2.5rem;
    padding-top: 1rem;
    border-top: 1px solid #eceff3;
}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
SEVERITY_COLORS = {"low": "green", "moderate": "orange", "high": "red"}


def badge(text, color="gray"):
    return f'<span class="badge badge-{color}">{html.escape(str(text))}</span>'


def severity_badge(sev):
    color = SEVERITY_COLORS.get(str(sev).lower(), "gray")
    return badge(str(sev).upper(), color)


def safety_badge(safety):
    s = str(safety).lower()
    if "not safe" in s:
        color = "red"
    elif s.startswith("safe") or "usually safe" in s:
        color = "green"
    else:
        color = "orange"
    return badge(str(safety), color)


def issue_card(issue):
    sev = str(issue.get("severity", "Unknown")).lower()
    side = "moderate" if sev == "moderate" else ("low" if sev == "low" else "high")
    title = html.escape(str(issue.get("title", "Unknown issue")))
    conf = issue.get("confidence", 0.0) or 0.0
    conf_pct = f"{conf * 100:.0f}%"
    repair = html.escape(str(issue.get("estimated_repair_eur", "N/A")))
    notes = html.escape(str(issue.get("notes", "")))
    return f"""
    <div class="issue-card {side}">
        <div class="issue-title">🔧 {title}</div>
        <div>
            {severity_badge(issue.get('severity', 'Unknown'))}
            {safety_badge(issue.get('safe_to_drive', 'Unknown'))}
            {badge('Match ' + conf_pct, 'blue')}
        </div>
        <div class="issue-meta">Estimated repair: €{repair}</div>
        <div class="issue-notes">{notes}</div>
    </div>
    """


def parse_repair_range(issues):
    nums = []
    for mi in issues:
        for n in re.findall("[0-9]+", str(mi.get("estimated_repair_eur", ""))):
            nums.append(int(n))
    return (min(nums), max(nums)) if nums else (None, None)


def render_results(data):
    issues = data.get("matched_issues", [])
    sev = data.get("overall_severity", "Unknown")
    safety = data.get("overall_safety", "Unknown")

    st.markdown("## 📋 Diagnosis report")

    lo, hi = parse_repair_range(issues)
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Overall severity", sev)
    c2.metric("Overall safety", safety)
    c3.metric("Issues matched", len(issues))
    c4.metric("Est. repair (€)", f"{lo}–{hi}" if lo is not None else "—")

    st.markdown("### 🔎 Extracted symptoms")
    symptoms = data.get("extracted_symptoms") or []
    if symptoms:
        chips = " ".join(badge(s, "blue") for s in symptoms)
        st.markdown(chips, unsafe_allow_html=True)
    else:
        st.caption("No keywords were extracted.")

    st.markdown("### 🧩 Matched issues")
    if issues:
        for mi in issues:
            st.markdown(issue_card(mi), unsafe_allow_html=True)
            with st.expander("Recommended actions", expanded=False):
                actions = mi.get("recommended_actions") or []
                if actions:
                    for a in actions:
                        st.markdown(f"- {a}")
                else:
                    st.caption("No specific actions returned.")
    else:
        st.info("No known fault matched. The assistant may still give general advice below.")

    st.markdown("### 💬 Assistant explanation")
    explanation = data.get("llm_explanation", "") or ""
    if explanation and not explanation.lower().startswith("llm not configured"):
        st.markdown(f'<div class="llm-box">{html.escape(explanation)}</div>', unsafe_allow_html=True)
    else:
        st.info("The LLM explanation is unavailable (Ollama model missing or offline). "
                "The rule-based results above are still valid.")


# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("## 🧰 Quick start")
    st.caption(f"API endpoint: `{API_HOST}`")

    st.markdown("### Try an example")
    examples = {
        "🛑 Brakes grinding": "loud grinding sound when braking, car pulls left",
        "♨️ Engine overheating": "engine temperature rising and steam coming from the hood",
        "🔋 No start / weak battery": "car won't start, just a clicking sound and dim lights",
        "🛞 Wheel vibration": "steering wheel shakes and vibrates at highway speed",
        "🔥 Burning oil smell": "strong burning oil smell and blue smoke from the exhaust",
    }
    for label, sample in examples.items():
        if st.button(label, width="stretch"):
            st.session_state["symptom_text"] = sample

    st.divider()
    st.markdown("### Backend status")
    if st.button("🔌 Check backend", width="stretch"):
        try:
            h = requests.get(API_HOST + "/health", timeout=15).json()
            if h.get("ollama_ready"):
                st.success(f"API & LLM ready — model `{h.get('ollama_model')}`")
            else:
                st.warning(f"API up, LLM degraded — model `{h.get('ollama_model')}` missing")
        except Exception as e:
            st.error("Backend unreachable — start the API first. " + str(e))

    st.divider()
    st.caption("Rule-based fault matching + local LLM (Ollama) explanations.")

# ---------------------------------------------------------------------------
# Hero
# ---------------------------------------------------------------------------
st.markdown(
    """
    <div class="motorsage-hero">
        <h1>🚗 MotorSage AI</h1>
        <p>Describe what's wrong with your car — get instant fault matching, severity &amp; safety guidance, plus an AI-written explanation.</p>
        <div>
            <span class="chip">⚙️ Rule-based matching</span>
            <span class="chip">🧠 Local LLM (Ollama)</span>
            <span class="chip">🛡️ Safety first</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Input form
# ---------------------------------------------------------------------------
with st.form("diag"):
    left, right = st.columns([3, 1])
    with left:
        st.markdown("#### Describe the symptoms")
        text = st.text_area(
            "Symptoms",
            placeholder="e.g. loud grinding sound when braking, car pulls left...",
            height=150,
            label_visibility="collapsed",
            key="symptom_text",
        )
    with right:
        st.markdown("#### Vehicle (optional)")
        make = st.text_input("Make", placeholder="Toyota")
        model = st.text_input("Model", placeholder="Corolla")
        year_input = st.text_input("Year", placeholder="2018")

    submitted = st.form_submit_button(
        "🔍 Diagnose my car", width="stretch", type="primary"
    )

# ---------------------------------------------------------------------------
# Diagnosis
# ---------------------------------------------------------------------------
if submitted:
    if not text.strip():
        st.error("Please describe the symptoms before diagnosing.")
    else:
        year = int(year_input) if year_input.strip().isdigit() else None
        payload = {
            "text": text,
            "car_make": make or None,
            "car_model": model or None,
            "year": year if year and year > 0 else None,
        }

        result = None
        error = None
        with st.status("🔬 Diagnosing your car...", expanded=True) as status:
            st.write("Extracting symptoms and matching against the fault database…")
            try:
                r = requests.post(API_HOST + "/diagnose", json=payload, timeout=180)
            except Exception as e:
                error = str(e)
                status.update(label="❌ Diagnosis failed", state="error", expanded=True)
            else:
                if r.status_code != 200:
                    error = f"API error {r.status_code}: {r.text}"
                    status.update(label=f"⚠️ API error {r.status_code}", state="error", expanded=True)
                else:
                    result = r.json()
                    status.update(label="✅ Diagnosis complete", state="complete", expanded=False)

        if error:
            st.error("Failed to call API: " + error)
        if result:
            render_results(result)

# ---------------------------------------------------------------------------
# Footer
# ---------------------------------------------------------------------------
st.markdown(
    '<div class="motorsage-footer">MotorSage AI — for guidance only. Always consult a qualified mechanic for serious issues.</div>',
    unsafe_allow_html=True,
)
