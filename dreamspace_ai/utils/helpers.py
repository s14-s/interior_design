"""
utils/helpers.py
-----------------
Small reusable helpers: session-state bootstrapping, image saving,
download-button rendering, and safe-formatting utilities.
"""

import base64
import io
import os
import uuid
from datetime import datetime

import streamlit as st
from PIL import Image

GENERATED_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "generated_images")
os.makedirs(GENERATED_DIR, exist_ok=True)


def init_session_state():
    """Set every default key DreamSpace AI relies on, once per session."""
    defaults = {
        "dark_mode": False,
        "form_data": {},
        "blueprint_prompt": None,
        "interior_prompts": {},
        "negative_prompt": None,
        "blueprint_image": None,
        "interior_images": {},
        "design_report": None,
        "generation_in_progress": False,
        "current_project_id": None,
        "chat_history": [],
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def new_id() -> str:
    return uuid.uuid4().hex[:10]


def save_image_bytes(image_bytes: bytes, prefix: str) -> str:
    """Persist raw image bytes to /generated_images and return the file path."""
    filename = f"{prefix}_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{new_id()}.png"
    path = os.path.join(GENERATED_DIR, filename)
    with open(path, "wb") as f:
        f.write(image_bytes)
    return path


def image_to_download_bytes(image: Image.Image) -> bytes:
    buf = io.BytesIO()
    image.save(buf, format="PNG")
    return buf.getvalue()


def render_download_button(image: Image.Image, label: str, filename: str, key: str):
    st.download_button(
        label=f"⬇️ {label}",
        data=image_to_download_bytes(image),
        file_name=filename,
        mime="image/png",
        key=key,
        use_container_width=True,
    )


def b64_image(image: Image.Image) -> str:
    return base64.b64encode(image_to_download_bytes(image)).decode("utf-8")


def safe_get(d: dict, *keys, default=""):
    """Nested-safe dict getter: safe_get(data, 'a', 'b', default='-')"""
    cur = d
    for k in keys:
        if not isinstance(cur, dict) or k not in cur:
            return default
        cur = cur[k]
    return cur if cur is not None else default


def truthy_list(d: dict, keys: list[str]) -> list[str]:
    """Return the subset of keys the user actually toggled on in a form dict."""
    return [k for k in keys if d.get(k)]


def format_currency(amount) -> str:
    try:
        return f"₹{float(amount):,.0f}"
    except (ValueError, TypeError):
        return str(amount)
