# Qalivo — AI Handwriting Generation Platform

> **Transform digital PDFs into realistic handwritten notebook pages.**

[![Tests](https://img.shields.io/badge/tests-15%20passed-brightgreen.svg)]()
[![FastAPI](https://img.shields.io/badge/FastAPI-0.165.0-009688.svg)]()
[![React](https://img.shields.io/badge/React-19.3-61DAFB.svg)]()
[![Python](https://img.shields.io/badge/Python-3.12-blue.svg)]()
[![License](https://img.shields.io/badge/License-MIT-purple.svg)]()

---

## 1. Product Overview

**Qalivo** converts digital PDFs (lecture notes, study guides, reports) into natural, realistic handwritten notebook pages.

### Dual Generation Engines:
1. **Font-Based Handwriting Engine (Available & Production-Ready)**:
   - Uses licensed handwriting typefaces (Kalam, Caveat, Patrick Hand, Dancing Script).
   - Simulates human hand dynamics: natural word baseline jitter, controlled spacing variations, realistic pen ink saturation, A4 notebook paper ruling, and red left margins.
2. **Custom AI Handwriting Model (Architecture & Pipeline Implemented)**:
   - Text-conditioned and writer-style-conditioned generative architecture (conditional GAN).
   - Designed for line-level handwriting synthesis trained strictly on consented datasets.
   - Falls back automatically to the high-fidelity font engine until custom model weights are trained.

---

## 2. Technology Stack

- **Frontend**: React 19, TypeScript, Vite, Tailwind CSS, Framer Motion, Zustand, Lucide React, React Dropzone.
- **Backend API**: Python 3.12, FastAPI, Pydantic v2, SQLAlchemy 2, SQLite (dev) / PostgreSQL (prod), Redis, Celery.
- **PDF & Image Processing**: PyMuPDF (`fitz`), Pillow (`PIL`), ReportLab (A4 vector canvas), custom compression engine.
- **AI/ML Infrastructure**: PyTorch conditional GAN architecture, dataset preprocessing, line segmentation, augmentation pipeline, MLflow tracking.
- **Deployment & Containers**: Docker, Docker Compose, Nginx.

---

## 3. Project Architecture

```
Qalivo/
├── frontend/                   # React + Vite + TypeScript SPA
│   ├── src/
│   │   ├── pages/              # Landing, Dashboard, Upload, Editor, Preview, Export
│   │   ├── services/           # Axios API Client
│   │   ├── stores/             # Zustand Global State
│   │   └── types/              # TypeScript Definitions
│   ├── package.json
│   └── vite.config.ts
│
├── backend/                    # FastAPI Backend Application
│   ├── app/
│   │   ├── api/v1/             # REST Endpoints (upload, convert, jobs, styles, etc.)
│   │   ├── core/               # Security, JWT Auth, Settings
│   │   ├── db/                 # SQLAlchemy Models and Engine
│   │   ├── schemas/            # Pydantic v2 Models
│   │   ├── services/           # PDF Processor, Font Engine, Notebook Renderer, Compression
│   │   └── workers/            # Celery Tasks and Conversion Pipeline
│   ├── fonts/                  # TrueType Handwriting Fonts (Kalam, Caveat, etc.)
│   ├── storage/                # Local Object Store (uploads, outputs)
│   ├── tests/                  # Pytest Unit & Integration Suite
│   └── pyproject.toml
│
├── ai-model/                   # Custom AI Handwriting Model Architecture
│   ├── datasets/               # Consented Dataset Loaders & Licensing Registry
│   ├── preprocessing/          # Image Normalization & Augmentation
│   ├── models/                 # TextEncoder, StyleEncoder, Generator, Discriminator
│   ├── training/               # GPU/CPU Training Pipeline
│   ├── inference/              # Model Loading & Line Generation Engine
│   └── configs/                # Hyperparameters & Model Configuration
│
├── handwriting-dataset/        # Consented Handwriting Samples & Annotations
│   ├── writer_001/
│   │   ├── images/             # Raw Line PNGs
│   │   └── annotations.json    # Transcriptions, Styles, and Metadata
│   └── metadata.csv            # Contributor Consent Audit
│
├── docker/                     # Production Container Configurations
│   ├── docker-compose.yml
│   ├── Dockerfile.backend
│   ├── Dockerfile.frontend
│   └── nginx.conf
│
└── README.md
```

---

## 4. API Endpoints

All endpoints are versioned under `/api/v1`:

| Method | Route | Description |
|---|---|---|
| `GET` | `/` | API status and root information |
| `GET` | `/health` | Healthcheck endpoint |
| `POST` | `/api/v1/upload` | Upload and validate PDF document |
| `POST` | `/api/v1/convert` | Start handwriting conversion job |
| `GET` | `/api/v1/jobs/{job_id}` | Poll conversion job status & progress |
| `GET` | `/api/v1/preview/{id}` | Stream document or page preview |
| `GET` | `/api/v1/styles` | List available handwriting styles |
| `POST` | `/api/v1/compress` | Compress generated PDF (3 modes) |
| `GET` | `/api/v1/download/{job_id}` | Download generated notebook PDF |
| `GET` | `/api/v1/history` | List recent document conversions |
| `POST` | `/api/v1/auth/register` | Register new user account |
| `POST` | `/api/v1/auth/login` | Login and retrieve JWT bearer token |

---

## 5. Setup & Running Instructions

### Local Development (Quickstart)

#### 1. Backend:
```bash
cd backend

# Run the test suite
python -m pytest tests -v

# Start the development server
python -m uvicorn app.main:app --reload --port 8000
```
API Documentation will be live at: `http://localhost:8000/docs`

#### 2. Frontend:
```bash
cd frontend
npm install
npm run dev
```
Web application interface will be live at: `http://localhost:5173`

---

## 6. Docker Deployment

Deploy the complete multi-service stack with a single command:

```bash
cd docker
docker compose up --build -d
```

Services started:
- **Frontend**: `http://localhost:3000`
- **Backend API**: `http://localhost:8000`
- **PostgreSQL**: Port `5432`
- **Redis Queue**: Port `6379`
- **Celery Worker**: Background conversion processor

---

## 7. AI Model & Dataset Ethics

- **Zero Unauthorized Training**: Customer-uploaded documents are strictly segregated in isolated storage and deleted after 24 hours. They are **never** used for model training.
- **Voluntary Dataset Collection**: All handwriting training samples in `handwriting-dataset/` are contributed by volunteers who sign explicit commercial licensing consent agreements.
- **Academic Dataset Restrictions**: Datasets such as IAM and CVL are marked as `RESEARCH_ONLY` in `ai-model/datasets/dataset_registry.py` and are excluded from production commercial training.

---

## 8. Automated Test Suite

Run the full automated test suite covering PDF validation, text structuring, font engine rendering, compression ratios, and full API integration:

```bash
cd backend
python -m pytest tests -v
```

Output:
```
tests/test_api.py::test_root_endpoint PASSED
tests/test_api.py::test_health_endpoint PASSED
tests/test_api.py::test_list_styles_endpoint PASSED
tests/test_api.py::test_auth_workflow PASSED
tests/test_api.py::test_full_document_conversion_and_download PASSED
tests/test_compression.py::test_stats_calculation PASSED
tests/test_compression.py::test_zero_original_size PASSED
tests/test_extraction.py::test_structure_text_paragraphs PASSED
tests/test_extraction.py::test_structure_text_bullet_points PASSED
tests/test_extraction.py::test_structure_text_heading_detection PASSED
tests/test_font_engine.py::test_font_engine_instantiation PASSED
tests/test_font_engine.py::test_notebook_canvas_creation PASSED
tests/test_font_engine.py::test_render_notebook_page PASSED
tests/test_upload.py::test_pdf_magic_bytes PASSED
tests/test_upload.py::test_invalid_pdf_bytes PASSED

15 passed in 2.09s
```

---

## 9. License

MIT License. Handwriting fonts (Kalam, Caveat, Patrick Hand, Dancing Script) are licensed under the SIL Open Font License 1.1.
