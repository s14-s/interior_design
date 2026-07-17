# 🏡 DreamSpace AI

**AI-powered interior design & floor plan generator.** Describe your dream
home and DreamSpace AI turns it into a full architectural blueprint,
photorealistic interior renders, and a personalized design + budget report —
built with **Streamlit**, **Groq** (`llama-3.3-70b-versatile`), and the
**Hugging Face Inference API** (FLUX.1 / SDXL).

---

## ✨ Features

- **Requirement intake form** — property details, rooms, accessibility,
  style, budget, materials, and free-text special requirements.
- **AI prompt engineering** — Groq turns raw form data into optimized,
  detailed prompts before anything is sent to an image model.
- **Floor plan generation** — one top-down architectural blueprint with
  room labels, doors, windows, staircase, and layout.
- **Interior gallery** — four photorealistic renders (living room, bedroom,
  kitchen, bathroom, or whichever rooms are most relevant to your request).
- **AI design report** — color palette, furniture, materials, flooring,
  lighting, space optimization, sustainability tips, Vastu/Feng Shui notes,
  and construction/interior cost estimates.
- **Saved Projects** — SQLite-backed history: save, rename, delete, and
  re-download any past design.
- **Premium UI** — glassmorphism, gradients, dark/light mode, skeleton
  loaders, and progress indicators — no default Streamlit look.
- **Graceful error handling** — missing keys, API failures, timeouts, and
  bad uploads all show friendly messages instead of stack traces.

---

## 🗂️ Project Structure

```
dreamspace_ai/
├── app.py                     # Home page + global config + sidebar nav
├── pages/
│   ├── 1_Generate_Design.py   # Requirement form + generation pipeline
│   └── 2_Saved_Projects.py    # Browse / rename / delete saved projects
├── services/
│   ├── groq_service.py        # Groq chat-completions wrapper
│   └── huggingface_service.py # HF Inference API image generation
├── prompts/
│   └── prompt_templates.py    # All system/instruction prompts
├── utils/
│   ├── styling.py              # Custom CSS (glassmorphism, gradients, themes)
│   └── helpers.py              # Session state, image I/O, download buttons
├── database/
│   └── db.py                  # SQLite persistence for saved projects
├── generated_images/          # Generated blueprint/interior PNGs land here
├── assets/                    # Static assets (logos, icons, etc.)
├── requirements.txt
├── .env.example
└── README.md
```

---

## 🚀 Setup

### 1. Clone & install

```bash
git clone <your-repo-url> dreamspace-ai
cd dreamspace-ai
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure API keys

```bash
cp .env.example .env
```

Edit `.env` and add:

- `GROQ_API_KEY` — get one free at [console.groq.com/keys](https://console.groq.com/keys)
- `HUGGINGFACE_API_TOKEN` — get one at [huggingface.co/settings/tokens](https://huggingface.co/settings/tokens)
  (needs Inference permission; some models like FLUX.1-dev may require
  accepting the model's license on its Hugging Face page first)

### 3. Run locally

```bash
streamlit run app.py
```

The app opens at `http://localhost:8501`. The Home, Generate Design, and
Saved Projects pages are all reachable from the sidebar.

---

## 🧠 How the AI pipeline works

```
Form inputs
   │
   ▼
Groq: analyze_requirements()        → structured JSON summary
   │
   ▼
Groq: generate_blueprint_prompt()   → 1 optimized blueprint prompt
Groq: generate_interior_prompts()   → 4 optimized interior prompts
   │
   ▼
Hugging Face: generate_blueprint_image()   → top-down floor plan
Hugging Face: generate_interior_image() x4 → interior renders
   │
   ▼
Groq: generate_design_report()      → colors, materials, budget, etc.
   │
   ▼
Results UI  →  optional Save to SQLite
```

Raw user input is **never** sent directly to the image model — every
image prompt is first engineered by Groq per `prompts/prompt_templates.py`.

---

## 🖼️ Image models

`services/huggingface_service.py` tries your configured model first, then
falls back through:

1. `black-forest-labs/FLUX.1-dev`
2. `black-forest-labs/FLUX.1-schnell`
3. `stabilityai/stable-diffusion-xl-base-1.0`
4. `SG161222/RealVisXL_V4.0`

Override the defaults via `HF_BLUEPRINT_MODEL` / `HF_INTERIOR_MODEL` in `.env`.

---

## ☁️ Deploying to Streamlit Community Cloud

1. Push this project to a public (or private, with Cloud access) GitHub repo.
2. Go to [share.streamlit.io](https://share.streamlit.io) and click
   **New app**.
3. Select your repo, branch, and set the main file path to `app.py`.
4. Under **Advanced settings → Secrets**, add:
   ```toml
   GROQ_API_KEY = "your_groq_api_key_here"
   HUGGINGFACE_API_TOKEN = "your_huggingface_token_here"
   ```
5. Deploy. Streamlit Cloud injects secrets as environment variables, so no
   code changes are needed — `os.getenv(...)` picks them up automatically.

**Note:** `generated_images/` and `database/dreamspace.db` are written to
the container's local (ephemeral) filesystem. On Streamlit Community Cloud
this storage resets on redeploy/restart — fine for demos, but for
persistent production use, swap in object storage (e.g. S3) and a hosted
database (e.g. Postgres/Supabase).

---

## 🛠️ Troubleshooting

| Symptom | Likely cause |
|---|---|
| "Groq API key is missing" | `.env` not loaded or `GROQ_API_KEY` unset |
| "Hugging Face API token is missing" | `.env` not loaded or `HUGGINGFACE_API_TOKEN` unset |
| Image generation returns 503 | Model is cold-loading on HF's side — the app auto-retries with `wait_for_model` |
| Image generation returns 403 | You haven't accepted that model's license on its Hugging Face page yet |
| Report fields look empty | The LLM response failed JSON parsing — retry generation; check console logs |

---

## 🔮 Roadmap / Extension Ideas

- 3D walkthroughs of generated floor plans
- AR preview of interiors via mobile
- CAD/DWG export of the blueprint
- Multi-user accounts with per-user saved projects
- Swap SQLite for Postgres for multi-instance deployments
- Streaming token-by-token report generation for a livelier UX

---

## 📄 License

Build freely on top of this scaffold — add your own license here.
