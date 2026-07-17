"""
pages/2_Saved_Projects.py
----------------------------
Browse, rename, delete, and reopen previously saved DreamSpace AI
projects. Images are re-loaded from disk (generated_images/) using the
paths stored in SQLite.
"""

import os

import streamlit as st
from dotenv import load_dotenv
from PIL import Image

from database.db import delete_project, get_project, init_db, list_projects, rename_project
from utils.helpers import init_session_state, render_download_button
from utils.styling import inject_global_css, theme_toggle

load_dotenv()
st.set_page_config(page_title="Saved Projects | DreamSpace AI", page_icon="📁", layout="wide")
init_session_state()
init_db()
inject_global_css()

with st.sidebar:
    st.markdown("### 🏡 DreamSpace AI")
    theme_toggle()
    st.markdown("---")
    st.page_link("app.py", label="🏠 Home")
    st.page_link("pages/1_Generate_Design.py", label="🎨 Generate Design")
    st.page_link("pages/2_Saved_Projects.py", label="📁 Saved Projects")

st.markdown("<div class='ds-section-title'>📁 Saved Projects</div>", unsafe_allow_html=True)

projects = list_projects()

if not projects:
    st.markdown(
        "<div class='glass-card'><p>You haven't saved any projects yet. "
        "Head to <b>Generate Design</b> to create your first one!</p></div>",
        unsafe_allow_html=True,
    )
    st.stop()

if "open_project_id" not in st.session_state:
    st.session_state.open_project_id = None


def _safe_load(path: str):
    if path and os.path.exists(path):
        try:
            return Image.open(path)
        except Exception:  # noqa: BLE001
            return None
    return None


for p in projects:
    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
    c1, c2, c3, c4 = st.columns([3, 2, 1, 1])
    with c1:
        st.markdown(f"**{p['name']}**")
        st.caption(f"Created {p['created_at']} · Updated {p['updated_at']}")
    with c2:
        new_name = st.text_input("Rename", value=p["name"], key=f"rename_{p['id']}", label_visibility="collapsed")
    with c3:
        if st.button("✏️ Rename", key=f"btn_rename_{p['id']}", use_container_width=True):
            rename_project(p["id"], new_name)
            st.rerun()
    with c4:
        if st.button("🗑️ Delete", key=f"btn_delete_{p['id']}", use_container_width=True):
            delete_project(p["id"])
            st.rerun()

    if st.button(
        "👁️ View Details" if st.session_state.open_project_id != p["id"] else "🔽 Hide Details",
        key=f"view_{p['id']}",
        use_container_width=True,
    ):
        st.session_state.open_project_id = None if st.session_state.open_project_id == p["id"] else p["id"]
        st.rerun()

    if st.session_state.open_project_id == p["id"]:
        full = get_project(p["id"])
        st.markdown("<div class='ds-divider'></div>", unsafe_allow_html=True)

        fd = full.get("form_data", {})
        if fd:
            tags = []
            for k in ["house_type", "interior_style", "budget", "facing"]:
                if fd.get(k):
                    tags.append(f"<span class='ds-pill'>{fd[k]}</span>")
            if fd.get("bedrooms") is not None:
                tags.append(f"<span class='ds-pill'>{fd['bedrooms']} BHK</span>")
            st.markdown(" ".join(tags), unsafe_allow_html=True)

        bp_img = _safe_load(full.get("blueprint_image_path", ""))
        if bp_img:
            st.markdown("##### 📐 Floor Plan")
            bcol1, bcol2 = st.columns([3, 1])
            with bcol1:
                st.image(bp_img, use_container_width=True)
            with bcol2:
                render_download_button(bp_img, "Download Blueprint", "blueprint.png", key=f"dl_bp_{p['id']}")

        interior_paths = full.get("interior_image_paths", {})
        if interior_paths:
            st.markdown("##### 🛋️ Interior Gallery")
            gcols = st.columns(2)
            for i, (room, path) in enumerate(interior_paths.items()):
                img = _safe_load(path)
                if img:
                    with gcols[i % 2]:
                        st.image(img, caption=room, use_container_width=True)
                        render_download_button(
                            img, f"Download {room}", f"{room.lower().replace(' ', '_')}.png",
                            key=f"dl_{p['id']}_{room}",
                        )

        report = full.get("design_report", {})
        if report:
            st.markdown("##### 🧠 Design Report")
            with st.expander("View full report"):
                if report.get("design_summary"):
                    st.write(report["design_summary"])
                for label, key in [
                    ("Furniture", "furniture_suggestions"),
                    ("Materials", "material_recommendations"),
                    ("Flooring", "flooring_recommendations"),
                    ("Lighting", "lighting_suggestions"),
                    ("Sustainability", "sustainability_tips"),
                    ("Shopping", "shopping_recommendations"),
                ]:
                    items = report.get(key, [])
                    if items:
                        st.markdown(f"**{label}**")
                        for item in items:
                            st.markdown(f"- {item}")
                constr = report.get("estimated_construction_cost", {})
                interior_cost = report.get("estimated_interior_cost", {})
                if constr or interior_cost:
                    cc1, cc2 = st.columns(2)
                    with cc1:
                        st.metric(
                            "Construction Cost",
                            f"₹{constr.get('low', 0):,.0f} – ₹{constr.get('high', 0):,.0f}",
                        )
                    with cc2:
                        st.metric(
                            "Interior Cost",
                            f"₹{interior_cost.get('low', 0):,.0f} – ₹{interior_cost.get('high', 0):,.0f}",
                        )

    st.markdown("</div>", unsafe_allow_html=True)
    st.write("")
