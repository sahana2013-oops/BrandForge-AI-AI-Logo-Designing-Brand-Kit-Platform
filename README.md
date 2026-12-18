# BrandForge AI — AI Logo Designing & Brand Kit Platform

> **Full-stack FastAPI + React 19 studio for AI-assisted logo creation, natural-language concept refinement, live vector symbol search, editable typography lockups, and one-click Brand Kit ZIP exports—with cloud LLM/diffusion support and full zero-key offline synthesis.**

[![Backend](https://img.shields.io/badge/Backend-FastAPI%20%2B%20SQLite%20%2B%20Pillow-2563EB?style=flat-square)](backend/app/main.py)
[![Frontend](https://img.shields.io/badge/Frontend-React%2019%20%2B%20Vite%20%2B%20Three.js-06B6D4?style=flat-square)](frontend)
[![Vector Engine](https://img.shields.io/badge/Vector%20Engine-resvg--py%20%2B%20vtracer-10B981?style=flat-square)](backend/app/vector_renderer.py)
[![Tests](https://img.shields.io/badge/Tests-Pytest%20API%20Suite-4F46E5?style=flat-square)](backend/tests/test_api.py)

*KLE Technological University, Hubballi — Team: Parvez Reshmi, Md Saqeeb Maniyar, Zabeerhusen A H, Sahana I K (Mentor: Supreeta)*

---

## Overview

**BrandForge AI** separates **symbol synthesis** from **editable brand typography** so brand names and taglines always render crisply while the AI explores visual directions, emblems, color palettes, and composition variants. Every project and concept iteration is persisted in SQLite with parent-child versioning (`parent_concept_id`, `version`, `refinement_instruction`) and exportable as transparent PNG lockups, scalable SVGs, or a complete Brand Kit ZIP archive.

### Key Capabilities

1. **Two-Stage Configurable GenAI Pipeline (with Zero-Key Offline Fallback)**
   - **Stage A — LLM Prompt Architect (`backend/app/llm_prompt_architect.py`)**: Converts a structured brand brief into multiple distinct logo specifications (title, direction type, rationale, archetype, primary/secondary/accent colors, typography style, image prompt, negative prompt) and supports iterative natural-language refinements.
   - **Stage B — Symbol Generator & Vector Compositor (`backend/app/image_generator.py`, `vector_renderer.py`, `semantic_engine.py`, `bespoke_svgs.py`)**: Generates clean brand marks using cloud diffusion APIs or the built-in offline **Parametric Vector Synthesizer** (`resvg-py`, `vtracer`, `Pillow`) backed by an open-vocabulary semantic decomposer and a compressed catalog of 9,200+ curated open-source vector symbols (`backend/app/data_catalog/vector_catalog.json.gz`).
   - **Stage C — Brand Lockup Compositor & Brand Kit Builder (`backend/app/image_processor.py`)**: Extracts RGBA alpha, renders light and dark preview lockups with editable typography (`font_family`, `font_size`, `letter_spacing`, `text_color`), checks WCAG contrast (`wcag_contrast_ratio`), derives monochrome (`black`/`white`) SVGs, and packages downloadable Brand Kit ZIP bundles (icon PNG, light/dark lockups, full-color + monochrome SVGs, Brand Book HTML & JSON).

2. **Supported AI Providers**

   | Stage | Hugging Face | Google Gemini | OpenAI | Offline / Zero-Key (`local_vector`) |
   |---|---|---|---|---|
   | **Stage A (Language)** | `Qwen/Qwen2.5-7B-Instruct` | `gemini-2.5-flash` | `gpt-4o-mini` | Rule-Augmented NLP Prompt Architect |
   | **Stage B (Image)** | `black-forest-labs/FLUX.1-schnell` / SDXL | `imagen-3.0-generate-002` | `dall-e-3` | Semantic Vector Catalog + `resvg-py` / `vtracer` Synthesizer |

   When `DEFAULT_PROVIDER=auto` (default), the backend automatically selects a configured cloud provider if an API key is present, or seamlessly runs in zero-key offline mode. Keys and models can also be configured at runtime in the UI via the **Model Settings** modal.

3. **Interactive Studio UI (`frontend/`)**
   - 3D interactive hero & motion system (`Three.js`, `BlossomCanvas.jsx`, `HeroSection.jsx`, `ScrollMotion.jsx`)
   - **3-Step Creation Flow**:
     1. **Brief Builder (`BriefStep.jsx`)**: Brand name, tagline, business type, target audience, visual style, palette, logo category, concept count, and live semantic symbol lookup (`/api/symbols/search`).
     2. **Concept Gallery (`ConceptGallery.jsx`)**: Side-by-side comparison of generated logo directions and versions.
     3. **Studio Inspector (`StudioInspector.jsx`)**: Live light/dark lockup preview, editable brand typography controls, natural-language concept refinement, PNG/SVG downloads, and one-click Brand Kit ZIP export.
   - **Project History Drawer (`HistoryDrawer.jsx`)**: Browse, reload, and delete saved SQLite projects and their generated assets.

---

## Project Structure

```text
BrandForge-AI/
├── backend/
│   ├── app/
│   │   ├── data_catalog/
│   │   │   ├── ATTRIBUTION.md          # Open-source vector corpus licenses (Game Icons, Tabler, Lucide)
│   │   │   └── vector_catalog.json.gz  # Indexed vector silhouette catalog
│   │   ├── bespoke_svgs.py             # Studio-authored multi-layer SVG geometry marks
│   │   ├── config.py                   # Provider configuration & runtime persistence
│   │   ├── database.py                 # SQLite schema & CRUD (projects, concepts)
│   │   ├── image_generator.py          # Cloud diffusion adapters + local vector synthesizer
│   │   ├── image_processor.py          # Pillow alpha extraction, lockups & Brand Kit ZIP builder
│   │   ├── llm_prompt_architect.py     # Stage A concept planner & refinement engine
│   │   ├── main.py                     # FastAPI REST API + static /assets hosting
│   │   ├── schemas.py                  # Pydantic v2 request/response schemas
│   │   ├── semantic_engine.py          # Open-vocabulary prompt decomposition & symbol matching
│   │   └── vector_renderer.py          # resvg-py SVG compositor, monochrome & contrast utilities
│   ├── tests/
│   │   └── test_api.py                 # Pytest end-to-end API & image pipeline tests
│   ├── .env.example                    # Environment configuration template
│   ├── pytest.ini
│   └── requirements.txt
├── frontend/
│   ├── public/landing-pages/           # Reference landing asset
│   ├── src/
│   │   ├── components/                 # BriefStep, ConceptGallery, StudioInspector, HistoryDrawer,
│   │   │                               # ModelSettingsModal, HeroSection, BlossomCanvas, etc.
│   │   ├── api.js                      # Backend API client
│   │   ├── App.jsx                     # Main workspace shell & state management
│   │   ├── index.css
│   │   ├── main.jsx
│   │   └── theme.js                    # Astryx design theme tokens
│   ├── index.html
│   ├── package.json
│   └── vite.config.js                  # Vite dev server (auto-proxies / auto-starts backend on :8001)
├── BrandForge_AI_Project_Report.docx   # Project report document
├── package.json                        # Root workspace scripts
├── start.bat                           # Windows one-click launcher
├── start.ps1                           # PowerShell launcher
└── README.md
```

---

## Tech Stack

- **Backend**: Python, FastAPI, Uvicorn, Pydantic v2, SQLite, Pillow, `resvg-py`, `vtracer`, `httpx`, `python-dotenv`, `pytest`
- **Frontend**: React 19, Vite, Three.js, `@astryxdesign/core`, `@stylexjs/stylex`, `@designcodeio/threeui`, `@heroicons/react`, `lucide-react`

---

## Quickstart

### Prerequisites
- **Python** 3.10+
- **Node.js** 18+ and **npm**

### 1. Backend Setup

```bash
cd backend
python -m venv .venv
```

Activate the virtual environment and install dependencies:
```powershell
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```
```bash
# macOS / Linux
source .venv/bin/activate
pip install -r requirements.txt
```

*(Optional)* Copy `backend/.env.example` to `backend/.env` and add `HF_TOKEN`, `GEMINI_API_KEY`, or `OPENAI_API_KEY` to enable cloud models. Leave keys blank to run in zero-key offline mode.

### 2. Frontend Setup & Launch

```bash
cd frontend
npm install
npm run dev
```

Or on Windows, run `start.bat` / `start.ps1`, or run `npm run dev` from the repository root (Vite starts the FastAPI backend on port `8001` if it is not already running).

- **Frontend UI**: `http://localhost:5173`
- **Backend API & Swagger Docs**: `http://127.0.0.1:8001/docs`

### Manual Two-Terminal Start

```powershell
# Terminal 1 (Backend)
cd backend
.\.venv\Scripts\python.exe -m uvicorn app.main:app --port 8001

# Terminal 2 (Frontend)
cd frontend
npm run dev
```

### Run Backend Tests

```powershell
cd backend
.\.venv\Scripts\python.exe -m pytest -v
```

---

## API Reference

Implemented in [`backend/app/main.py`](backend/app/main.py):

| Method & Path | Purpose |
|---|---|
| `GET /api/health` | Service health check and active provider summary |
| `GET /api/providers` | Inspect configured AI providers (keys masked) |
| `POST /api/providers` | Update provider selection, models, or API keys at runtime |
| `POST /api/providers/test` | Verify connectivity for a configured cloud provider |
| `GET /api/projects` | List saved branding projects and their concept versions |
| `GET /api/projects/{project_id}` | Fetch a single project and its concepts |
| `DELETE /api/projects/{project_id}` | Delete a project and its generated assets |
| `POST /api/generate` | Generate multi-concept logo proposals from a brand brief |
| `POST /api/concepts/{concept_id}/refine` | Refine an existing concept with a natural-language instruction |
| `POST /api/concepts/{concept_id}/export` | Render and download a high-resolution PNG lockup |
| `GET /api/concepts/{concept_id}/svg?tone=color\|black\|white` | Download scalable SVG in full color or monochrome |
| `GET /api/concepts/{concept_id}/brand-kit` | Download complete Brand Kit ZIP (PNGs, SVGs, Brand Book HTML & JSON) |
| `GET /api/symbols/search?q=...` | Search the 9,200+ symbol vector catalog via semantic decomposition |

---

## Vector Corpus Attribution

See [`backend/app/data_catalog/ATTRIBUTION.md`](backend/app/data_catalog/ATTRIBUTION.md) for open-source vector icon attribution (`game-icons` CC-BY-3.0, `tabler` MIT, `lucide` ISC).
