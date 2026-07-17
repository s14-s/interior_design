"""
app.py
------
DreamSpace AI - main entrypoint.
Handles global page config, env loading, DB init, and renders the
Home / landing page. "Generate Design" and "Saved Projects" live in
the pages/ folder and appear automatically in Streamlit's sidebar nav.
"""

import os

import streamlit as st
from dotenv import load_dotenv

from database.db import init_db
from utils.helpers import init_session_state
from utils.styling import inject_global_css, theme_toggle

load_dotenv()

st.set_page_config(
    page_title="DreamSpace AI | AI Interior & Floor Plan Generator",
    page_icon="🏡",
    layout="wide",
    initial_sidebar_state="expanded",
)

init_session_state()
init_db()
inject_global_css()

# ---------------------------------------------------------------- sidebar
with st.sidebar:
    st.markdown("### 🏡 DreamSpace AI")
    st.caption("AI-powered home design studio")
    theme_toggle()
    st.markdown("---")
    st.page_link("app.py", label="🏠 Home")
    st.page_link("pages/1_Generate_Design.py", label="🎨 Generate Design")
    st.page_link("pages/2_Saved_Projects.py", label="📁 Saved Projects")
    st.markdown("---")
    missing_keys = []
    if not os.getenv("GROQ_API_KEY"):
        missing_keys.append("GROQ_API_KEY")
    if not os.getenv("HUGGINGFACE_API_TOKEN"):
        missing_keys.append("HUGGINGFACE_API_TOKEN")
    if missing_keys:
        st.warning(
            "Missing: " + ", ".join(missing_keys) +
            "\n\nAdd them to your `.env` file to enable generation.",
            icon="⚠️",
        )
    else:
        st.success("API keys detected", icon="✅")

# ---------------------------------------------------------------- hero
st.markdown(
    """
    <div class="ds-hero">
        <h1>Design Your Dream Home with AI</h1>
        <p>Turn your requirements into a complete architectural blueprint,
        photorealistic interiors, and a personalized design report —
        powered by Groq and Hugging Face, in minutes.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

col1, col2, col3 = st.columns([1, 1, 1])
with col2:
    if st.button("✨ Start Designing", use_container_width=True):
        st.switch_page("pages/1_Generate_Design.py")

st.markdown("<div class='ds-divider'></div>", unsafe_allow_html=True)

# ---------------------------------------------------------------- features
st.markdown("<div class='ds-section-title'>Why DreamSpace AI</div>", unsafe_allow_html=True)

features = [
    ("📐", "Instant Floor Plans", "AI-generated top-down architectural blueprints tailored to your plot and rooms."),
    ("🛋️", "Photorealistic Interiors", "Four magazine-quality interior renders for the rooms that matter most to you."),
    ("🧠", "Smart Recommendations", "Groq-powered advice on colors, materials, furniture, and layout optimization."),
    ("💰", "Budget Estimation", "Realistic construction and interior cost ranges based on your requirements."),
    ("📁", "Save & Revisit", "Keep every generated design, rename projects, and download assets anytime."),
    ("🌗", "Premium Experience", "A fast, modern, glassmorphic interface with dark and light modes."),
]

cols = st.columns(3)
for i, (icon, title, desc) in enumerate(features):
    with cols[i % 3]:
        st.markdown(
            f"""
            <div class="feature-card">
                <div class="icon">{icon}</div>
                <h4>{title}</h4>
                <p>{desc}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.write("")

st.markdown("<div class='ds-divider'></div>", unsafe_allow_html=True)

# ---------------------------------------------------------------- workflow
st.markdown("<div class='ds-section-title'>How It Works</div>", unsafe_allow_html=True)

steps = [
    "Tell us about your dream home — property details, rooms, style, and budget.",
    "Groq analyzes your requirements and writes optimized image-generation prompts.",
    "Hugging Face generates your floor plan and four interior renders.",
    "Groq produces a full design report — colors, materials, budget, and more.",
    "Save your project, download every asset, and revisit or regenerate anytime.",
]

for i, step in enumerate(steps, start=1):
    st.markdown(
        f"""
        <div class="ds-step">
            <div class="ds-step-num">{i}</div>
            <div>{step}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.markdown("<div class='ds-divider'></div>", unsafe_allow_html=True)

# ---------------------------------------------------------------- example gallery (static placeholders)
st.markdown("<div class='ds-section-title'>Example Styles</div>", unsafe_allow_html=True)
st.caption("Every design DreamSpace AI generates is unique to your inputs — here are a few of the styles it supports.")

style_cols = st.columns(4)
example_styles = ["Modern", "Scandinavian", "Industrial", "Luxury"]
for i, style in enumerate(example_styles):
    with style_cols[i]:
        st.markdown(
            f"<div class='glass-card' style='text-align:center;'><h4>{style}</h4>"
            f"<span class='ds-pill'>AI-generated</span></div>",
            unsafe_allow_html=True,
        )

st.markdown("<div class='ds-divider'></div>", unsafe_allow_html=True)

col1, col2, col3 = st.columns([1, 1, 1])
with col2:
    if st.button("🚀 Create My Design Now", use_container_width=True, key="cta_bottom"):
        st.switch_page("pages/1_Generate_Design.py")
