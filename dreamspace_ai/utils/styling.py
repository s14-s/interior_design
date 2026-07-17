"""
utils/styling.py
-----------------
Central place for every bit of custom CSS used across DreamSpace AI.
Keeping it in one module means every page gets an identical, premium
look instead of the default Streamlit theme.
"""

import streamlit as st


def _base_css(dark: bool) -> str:
    """Return the full CSS block, tuned for either dark or light mode."""

    if dark:
        bg_grad = "linear-gradient(135deg, #0f0c29 0%, #302b63 50%, #24243e 100%)"
        card_bg = "rgba(255, 255, 255, 0.06)"
        card_border = "rgba(255, 255, 255, 0.12)"
        text_primary = "#f5f5f7"
        text_secondary = "#c7c7d9"
        sidebar_bg = "linear-gradient(180deg, #1a1a2e 0%, #16213e 100%)"
    else:
        bg_grad = "linear-gradient(135deg, #f5f7ff 0%, #eef1ff 40%, #fdf2f8 100%)"
        card_bg = "rgba(255, 255, 255, 0.65)"
        card_border = "rgba(120, 120, 180, 0.18)"
        text_primary = "#1f1f33"
        text_secondary = "#54546b"
        sidebar_bg = "linear-gradient(180deg, #ffffff 0%, #f1f2ff 100%)"

    return f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700;800&family=Inter:wght@300;400;500;600&display=swap');

    html, body, [class*="css"] {{
        font-family: 'Inter', sans-serif;
        color: {text_primary};
    }}

    h1, h2, h3, h4, .ds-heading {{
        font-family: 'Poppins', sans-serif !important;
        font-weight: 700 !important;
    }}

    /* App background */
    .stApp {{
        background: {bg_grad};
        background-attachment: fixed;
    }}

    /* Hide default Streamlit chrome */
    #MainMenu {{visibility: hidden;}}
    footer {{visibility: hidden;}}
    header {{background: transparent !important;}}

    /* Sidebar */
    section[data-testid="stSidebar"] {{
        background: {sidebar_bg};
        border-right: 1px solid {card_border};
    }}

    /* Glass card */
    .glass-card {{
        background: {card_bg};
        border: 1px solid {card_border};
        border-radius: 20px;
        padding: 1.6rem 1.8rem;
        backdrop-filter: blur(18px);
        -webkit-backdrop-filter: blur(18px);
        box-shadow: 0 8px 32px rgba(31, 38, 135, 0.10);
        margin-bottom: 1.2rem;
        transition: transform 0.25s ease, box-shadow 0.25s ease;
    }}
    .glass-card:hover {{
        transform: translateY(-3px);
        box-shadow: 0 12px 40px rgba(31, 38, 135, 0.18);
    }}

    /* Hero */
    .ds-hero {{
        text-align: center;
        padding: 3.5rem 1rem 2.5rem 1rem;
    }}
    .ds-hero h1 {{
        font-size: 3.2rem;
        background: linear-gradient(90deg, #7c3aed, #ec4899, #f97316);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        margin-bottom: 0.4rem;
        animation: gradientShift 6s ease infinite;
        background-size: 200% 200%;
    }}
    .ds-hero p {{
        font-size: 1.15rem;
        color: {text_secondary};
        max-width: 640px;
        margin: 0 auto;
    }}
    @keyframes gradientShift {{
        0% {{background-position: 0% 50%;}}
        50% {{background-position: 100% 50%;}}
        100% {{background-position: 0% 50%;}}
    }}

    /* Feature card */
    .feature-card {{
        background: {card_bg};
        border: 1px solid {card_border};
        border-radius: 18px;
        padding: 1.4rem;
        text-align: center;
        backdrop-filter: blur(14px);
        height: 100%;
        transition: transform 0.2s ease;
    }}
    .feature-card:hover {{ transform: translateY(-4px) scale(1.01); }}
    .feature-card .icon {{ font-size: 2.2rem; margin-bottom: 0.5rem; }}
    .feature-card h4 {{ margin: 0.3rem 0; color: {text_primary}; }}
    .feature-card p {{ color: {text_secondary}; font-size: 0.92rem; }}

    /* Buttons */
    div.stButton > button, .stDownloadButton > button {{
        background: linear-gradient(90deg, #7c3aed, #ec4899);
        color: white !important;
        border: none;
        border-radius: 12px;
        padding: 0.6rem 1.4rem;
        font-weight: 600;
        transition: all 0.2s ease;
        box-shadow: 0 4px 14px rgba(124, 58, 237, 0.35);
    }}
    div.stButton > button:hover, .stDownloadButton > button:hover {{
        transform: translateY(-2px);
        box-shadow: 0 8px 20px rgba(124, 58, 237, 0.45);
    }}

    /* Badges / pills */
    .ds-pill {{
        display: inline-block;
        padding: 0.25rem 0.8rem;
        border-radius: 999px;
        background: rgba(124, 58, 237, 0.14);
        color: #7c3aed;
        font-size: 0.78rem;
        font-weight: 600;
        margin: 0.15rem;
    }}

    /* Section title with gradient underline */
    .ds-section-title {{
        font-size: 1.6rem;
        font-weight: 700;
        margin: 1.6rem 0 0.8rem 0;
        position: relative;
        display: inline-block;
    }}
    .ds-section-title::after {{
        content: "";
        display: block;
        width: 60%;
        height: 4px;
        border-radius: 4px;
        margin-top: 4px;
        background: linear-gradient(90deg, #7c3aed, #ec4899);
    }}

    /* Progress / skeleton */
    .skeleton {{
        border-radius: 16px;
        background: linear-gradient(90deg, rgba(150,150,180,0.15) 25%, rgba(150,150,180,0.3) 37%, rgba(150,150,180,0.15) 63%);
        background-size: 400% 100%;
        animation: skeleton-loading 1.4s ease infinite;
        height: 220px;
        width: 100%;
    }}
    @keyframes skeleton-loading {{
        0% {{ background-position: 100% 50%; }}
        100% {{ background-position: 0 50%; }}
    }}

    /* Step indicator */
    .ds-step {{
        display: flex;
        align-items: center;
        gap: 0.6rem;
        margin-bottom: 0.4rem;
    }}
    .ds-step-num {{
        width: 28px; height: 28px;
        border-radius: 50%;
        background: linear-gradient(90deg, #7c3aed, #ec4899);
        color: white;
        display: flex; align-items: center; justify-content: center;
        font-size: 0.85rem; font-weight: 700;
        flex-shrink: 0;
    }}

    /* Image card */
    .img-card {{
        border-radius: 18px;
        overflow: hidden;
        border: 1px solid {card_border};
        background: {card_bg};
        backdrop-filter: blur(14px);
    }}

    /* Divider */
    .ds-divider {{
        height: 1px;
        background: linear-gradient(90deg, transparent, {card_border}, transparent);
        margin: 1.4rem 0;
    }}
    </style>
    """


def inject_global_css():
    """Call once per page to apply the current theme."""
    dark = st.session_state.get("dark_mode", False)
    st.markdown(_base_css(dark), unsafe_allow_html=True)


def theme_toggle():
    """Render a small dark/light mode toggle. Meant for the sidebar."""
    if "dark_mode" not in st.session_state:
        st.session_state.dark_mode = False
    st.session_state.dark_mode = st.toggle(
        "🌙 Dark mode", value=st.session_state.dark_mode
    )
