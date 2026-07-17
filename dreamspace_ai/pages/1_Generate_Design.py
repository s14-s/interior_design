"""
pages/1_Generate_Design.py
----------------------------
The core DreamSpace AI workflow:
customer form -> Groq requirement analysis -> Groq prompt generation
-> Hugging Face image generation -> Groq design report -> results UI.
"""

import os

import streamlit as st
from dotenv import load_dotenv

from database.db import save_project
from prompts.prompt_templates import NEGATIVE_PROMPT_DEFAULT
from services.groq_service import (
    GroqServiceError,
    analyze_requirements,
    generate_blueprint_prompt,
    generate_design_report,
    generate_interior_prompts,
)
from services.huggingface_service import (
    HuggingFaceServiceError,
    generate_blueprint_image,
    generate_interior_image,
)
from utils.helpers import (
    init_session_state,
    new_id,
    render_download_button,
    save_image_bytes,
    truthy_list,
)
from utils.styling import inject_global_css, theme_toggle

load_dotenv()
st.set_page_config(page_title="Generate Design | DreamSpace AI", page_icon="🎨", layout="wide")
init_session_state()
inject_global_css()

with st.sidebar:
    st.markdown("### 🏡 DreamSpace AI")
    theme_toggle()
    st.markdown("---")
    st.page_link("app.py", label="🏠 Home")
    st.page_link("pages/1_Generate_Design.py", label="🎨 Generate Design")
    st.page_link("pages/2_Saved_Projects.py", label="📁 Saved Projects")

st.markdown("<div class='ds-section-title'>🎨 Generate Your Design</div>", unsafe_allow_html=True)
st.caption("Fill in as much detail as you'd like — the more context you give, the more tailored your design will be.")

ROOM_TOGGLES = [
    "Living Room", "Dining Room", "Balcony", "Parking", "Garden",
    "Swimming Pool", "Terrace", "Home Office", "Prayer Room", "Gym",
    "Kids Room", "Guest Room", "Store Room", "Laundry", "Walk-in Closet",
]
ACCESSIBILITY_TOGGLES = ["Wheelchair Friendly", "Senior Citizen Friendly", "Pet Friendly"]

# ============================================================== FORM
with st.form("design_form", border=False):

    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
    st.markdown("#### 🏠 Property Details")
    c1, c2, c3 = st.columns(3)
    with c1:
        house_type = st.selectbox("House Type", ["Apartment", "Villa", "Duplex", "Independent House", "Studio"])
        num_floors = st.number_input("Number of Floors", min_value=1, max_value=10, value=1)
    with c2:
        plot_length = st.number_input("Plot Length (ft)", min_value=0.0, value=40.0, step=1.0)
        plot_width = st.number_input("Plot Width (ft)", min_value=0.0, value=30.0, step=1.0)
    with c3:
        facing = st.selectbox("Preferred Facing", ["North", "South", "East", "West"])
        kitchen_type = st.selectbox("Kitchen Type", ["Open Kitchen", "Closed Kitchen", "Modular Kitchen", "Island Kitchen"])

    c4, c5 = st.columns(2)
    with c4:
        bedrooms = st.number_input("Number of Bedrooms", min_value=0, max_value=10, value=3)
    with c5:
        bathrooms = st.number_input("Number of Bathrooms", min_value=0, max_value=10, value=2)
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
    st.markdown("#### 🧩 Rooms & Features")
    room_cols = st.columns(3)
    selected_rooms = {}
    for i, room in enumerate(ROOM_TOGGLES):
        with room_cols[i % 3]:
            selected_rooms[room] = st.checkbox(room, key=f"room_{room}")

    st.markdown("###### Accessibility")
    acc_cols = st.columns(3)
    selected_accessibility = {}
    for i, feat in enumerate(ACCESSIBILITY_TOGGLES):
        with acc_cols[i % 3]:
            selected_accessibility[feat] = st.checkbox(feat, key=f"acc_{feat}")
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
    st.markdown("#### 🎨 Style & Budget")
    c6, c7 = st.columns(2)
    with c6:
        budget = st.select_slider("Budget", options=["Low", "Medium", "Premium", "Luxury"], value="Medium")
        interior_style = st.selectbox(
            "Interior Style",
            ["Modern", "Minimalist", "Scandinavian", "Industrial", "Luxury",
             "Traditional", "Japanese", "Rustic", "Bohemian", "Contemporary"],
        )
        furniture_style = st.text_input("Furniture Style (optional)", placeholder="e.g. Mid-century, custom-built")
    with c7:
        color_preferences = st.text_input("Color Preferences", placeholder="e.g. warm neutrals, sage green accents")
        lighting_preferences = st.text_input("Lighting Preferences", placeholder="e.g. warm ambient, smart lighting")
        storage_requirement = st.text_input("Storage Requirement", placeholder="e.g. built-in wardrobes, pantry storage")

    c8, c9, c10 = st.columns(3)
    with c8:
        floor_material = st.text_input("Floor Material", placeholder="e.g. oak, marble, vitrified tiles")
    with c9:
        wall_finish = st.text_input("Wall Finish", placeholder="e.g. textured paint, wood paneling")
    with c10:
        ceiling_style = st.text_input("Ceiling Style", placeholder="e.g. false ceiling with cove lighting")
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
    st.markdown("#### 📝 Special Requirements")
    st.caption('Examples: "I need a meditation room." · "I want smart lighting." · "I love indoor plants." · "I want a home theatre."')
    special_requirements = st.text_area("Anything else you'd like included?", height=90)

    uploaded_images = st.file_uploader(
        "Upload Inspiration Images (optional)",
        type=["png", "jpg", "jpeg"],
        accept_multiple_files=True,
    )
    st.markdown("</div>", unsafe_allow_html=True)

    submitted = st.form_submit_button("🪄 Generate My Design", use_container_width=True)

# ============================================================== PIPELINE
if submitted:
    form_data = {
        "house_type": house_type,
        "num_floors": num_floors,
        "plot_size": {"length_ft": plot_length, "width_ft": plot_width},
        "facing": facing,
        "bedrooms": bedrooms,
        "bathrooms": bathrooms,
        "kitchen_type": kitchen_type,
        "rooms_requested": truthy_list(selected_rooms, ROOM_TOGGLES),
        "accessibility": truthy_list(selected_accessibility, ACCESSIBILITY_TOGGLES),
        "budget": budget,
        "interior_style": interior_style,
        "furniture_style": furniture_style,
        "color_preferences": color_preferences,
        "lighting_preferences": lighting_preferences,
        "storage_requirement": storage_requirement,
        "floor_material": floor_material,
        "wall_finish": wall_finish,
        "ceiling_style": ceiling_style,
        "special_requirements": special_requirements,
        "inspiration_images_uploaded": len(uploaded_images) if uploaded_images else 0,
    }
    st.session_state.form_data = form_data
    st.session_state.blueprint_image = None
    st.session_state.interior_images = {}
    st.session_state.design_report = None
    st.session_state.current_project_id = new_id()

    progress = st.progress(0, text="Analyzing your requirements...")
    try:
        analysis = analyze_requirements(form_data)
        progress.progress(15, text="Writing blueprint prompt...")

        blueprint_prompt = generate_blueprint_prompt(analysis, form_data)
        st.session_state.blueprint_prompt = blueprint_prompt
        progress.progress(30, text="Writing interior prompts...")

        interior_prompts = generate_interior_prompts(analysis, form_data)
        st.session_state.interior_prompts = interior_prompts
        st.session_state.negative_prompt = NEGATIVE_PROMPT_DEFAULT
        progress.progress(45, text="Generating floor plan blueprint...")

        blueprint_img = generate_blueprint_image(blueprint_prompt, NEGATIVE_PROMPT_DEFAULT)
        st.session_state.blueprint_image = blueprint_img
        bp_path = save_image_bytes(
            __import__("utils.helpers", fromlist=["image_to_download_bytes"]).image_to_download_bytes(blueprint_img),
            "blueprint",
        )
        st.session_state.blueprint_image_path = bp_path
        progress.progress(55, text="Generating interior renders...")

        interior_images = {}
        interior_paths = {}
        n_rooms = max(len(interior_prompts), 1)
        for idx, (room_name, room_prompt) in enumerate(interior_prompts.items()):
            progress.progress(
                55 + int(35 * (idx + 1) / n_rooms),
                text=f"Rendering {room_name}...",
            )
            img = generate_interior_image(room_prompt, NEGATIVE_PROMPT_DEFAULT)
            interior_images[room_name] = img
            interior_paths[room_name] = save_image_bytes(
                __import__("utils.helpers", fromlist=["image_to_download_bytes"]).image_to_download_bytes(img),
                room_name.lower().replace(" ", "_"),
            )
        st.session_state.interior_images = interior_images
        st.session_state.interior_image_paths = interior_paths
        progress.progress(92, text="Writing your design report...")

        report = generate_design_report(analysis, form_data)
        st.session_state.design_report = report
        progress.progress(100, text="Done!")
        st.success("Your design is ready! Scroll down to explore it. 🎉")

    except GroqServiceError as e:
        st.error(f"AI planning failed: {e}")
    except HuggingFaceServiceError as e:
        st.error(f"Image generation failed: {e}")
    except Exception as e:  # noqa: BLE001
        st.error(f"Something went wrong: {e}")

# ============================================================== RESULTS
if st.session_state.get("blueprint_image") is not None:
    st.markdown("<div class='ds-divider'></div>", unsafe_allow_html=True)
    st.markdown("<div class='ds-section-title'>📐 Floor Plan</div>", unsafe_allow_html=True)

    bcol1, bcol2 = st.columns([2, 1])
    with bcol1:
        st.markdown("<div class='img-card'>", unsafe_allow_html=True)
        st.image(st.session_state.blueprint_image, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)
    with bcol2:
        st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
        render_download_button(
            st.session_state.blueprint_image, "Download Blueprint",
            "dreamspace_blueprint.png", key="dl_blueprint",
        )
        if st.button("🔁 Regenerate Blueprint", use_container_width=True, key="regen_blueprint"):
            try:
                with st.spinner("Regenerating blueprint..."):
                    img = generate_blueprint_image(
                        st.session_state.blueprint_prompt, st.session_state.negative_prompt
                    )
                    st.session_state.blueprint_image = img
                    st.rerun()
            except HuggingFaceServiceError as e:
                st.error(str(e))
        st.caption("Saving happens from the 'Save Project' button below.")
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<div class='ds-divider'></div>", unsafe_allow_html=True)
    st.markdown("<div class='ds-section-title'>🛋️ Interior Gallery</div>", unsafe_allow_html=True)

    gallery_cols = st.columns(2)
    for i, (room_name, img) in enumerate(st.session_state.interior_images.items()):
        with gallery_cols[i % 2]:
            st.markdown("<div class='img-card'>", unsafe_allow_html=True)
            st.image(img, caption=room_name, use_container_width=True)
            gc1, gc2 = st.columns(2)
            with gc1:
                render_download_button(
                    img, "Download", f"dreamspace_{room_name.lower().replace(' ', '_')}.png",
                    key=f"dl_{room_name}",
                )
            with gc2:
                if st.button("🔁 Regenerate", use_container_width=True, key=f"regen_{room_name}"):
                    try:
                        with st.spinner(f"Regenerating {room_name}..."):
                            new_img = generate_interior_image(
                                st.session_state.interior_prompts[room_name],
                                st.session_state.negative_prompt,
                            )
                            st.session_state.interior_images[room_name] = new_img
                            st.rerun()
                    except HuggingFaceServiceError as e:
                        st.error(str(e))
            with st.expander("🔍 Full screen / prompt used"):
                st.image(img, use_container_width=True)
                st.code(st.session_state.interior_prompts.get(room_name, ""), language="text")
            st.markdown("</div>", unsafe_allow_html=True)
            st.write("")

    # ---------------------------------------------------------- report
    if st.session_state.get("design_report"):
        st.markdown("<div class='ds-divider'></div>", unsafe_allow_html=True)
        st.markdown("<div class='ds-section-title'>🧠 AI Design Report</div>", unsafe_allow_html=True)
        report = st.session_state.design_report

        with st.expander("📋 Design Summary", expanded=True):
            st.write(report.get("design_summary", "—"))

        with st.expander("🎨 Color Palette"):
            colors = report.get("color_palette", [])
            if colors:
                swatch_cols = st.columns(min(len(colors), 8))
                for i, color in enumerate(colors[:8]):
                    with swatch_cols[i]:
                        st.markdown(
                            f"<div style='background:{color if color.startswith('#') else '#999'};"
                            f"height:50px;border-radius:10px;border:1px solid rgba(0,0,0,0.1);'></div>"
                            f"<p style='text-align:center;font-size:0.8rem;'>{color}</p>",
                            unsafe_allow_html=True,
                        )

        simple_sections = [
            ("🪑 Furniture Suggestions", "furniture_suggestions"),
            ("🧱 Material Recommendations", "material_recommendations"),
            ("🪵 Flooring Recommendations", "flooring_recommendations"),
            ("🎨 Wall Finish Recommendations", "wall_finish_recommendations"),
            ("💡 Lighting Suggestions", "lighting_suggestions"),
            ("📦 Space Optimization", "space_optimization"),
            ("🌱 Sustainability Tips", "sustainability_tips"),
            ("🧭 Vastu / Feng Shui Suggestions", "vastu_feng_shui_suggestions"),
            ("🛍️ Shopping Recommendations", "shopping_recommendations"),
        ]
        for title, key in simple_sections:
            items = report.get(key, [])
            if items:
                with st.expander(title):
                    for item in items:
                        st.markdown(f"- {item}")

        with st.expander("💰 Estimated Costs", expanded=True):
            cc1, cc2 = st.columns(2)
            constr = report.get("estimated_construction_cost", {})
            interior_cost = report.get("estimated_interior_cost", {})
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

    # ---------------------------------------------------------- save
    st.markdown("<div class='ds-divider'></div>", unsafe_allow_html=True)
    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
    st.markdown("#### 💾 Save This Project")
    project_name = st.text_input("Project Name", value=f"{st.session_state.form_data.get('house_type', 'My')} Design")
    if st.button("💾 Save Project", use_container_width=True):
        save_project(
            st.session_state.current_project_id,
            project_name,
            {
                "form_data": st.session_state.form_data,
                "blueprint_prompt": st.session_state.blueprint_prompt,
                "interior_prompts": st.session_state.interior_prompts,
                "negative_prompt": st.session_state.negative_prompt,
                "blueprint_image_path": st.session_state.get("blueprint_image_path", ""),
                "interior_image_paths": st.session_state.get("interior_image_paths", {}),
                "design_report": st.session_state.design_report,
            },
        )
        st.success(f"Saved as '{project_name}'. View it anytime in Saved Projects.")
    st.markdown("</div>", unsafe_allow_html=True)
