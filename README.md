# Mediation Server (Python API Engine + React HR Admin Dashboard)

An enterprise-grade, standalone **Mediation Server** architecture combining:
- **Python Flask REST API Engine** (Port `8000`)
- **React HR Admin Console Dashboard** (Port `5173`)
- **AI Resume Parser & Pipeline** (PDF, DOCX, TXT parsing)
- **MySQL Database & JSON Storage Engine**

---

## 🏗️ Project Architecture

```
c:\xampp\htdocs\resume-match-ai-main-new\
├── 📁 python/                  # Python Backend Engine & APIs
│   ├── mediation_api.py        # REST API Engine (Port 8000)
│   ├── resume_parser.py       # AI Resume Parser (PDF, DOCX, TXT)
│   ├── resume_pipeline.py     # Batch Extraction & Processing Pipeline
│   ├── .env                   # Environment & Database Configuration
│   └── requirements.txt       # Python Dependencies
│
├── 📁 src/                     # React HR Admin Dashboard Console
│   ├── components/            # UI Components & Data Views
│   ├── lib/                   # Mediation API Server Functions & Matching
│   └── routes/                # Dashboard Route Pages
│
├── 📄 .env                    # Root Environment Configuration
├── 📄 start_mediation_server.bat # One-click Launcher (API: 8000, UI: 5173)
├── 📄 test_mediation_server.py # Automated API Test Suite
├── 📄 reset_database.bat      # Database Reset Script
├── 📄 requirements.txt        # Python Requirements
└── 📄 README.md               # Project Documentation
```

---

## ⚡ Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
npm install
```

### 2. Launch Services (One-Click)
Double click `start_mediation_server.bat` or run:
```bash
python python/mediation_api.py
npm run dev
```

### 3. Verification Test Suite
To test all API endpoints (`/api/health`, `/api/process-zip`, `/api/synopses`, `/api/candidates/<id>/contact`, `/api/fulfill-order`):
```bash
python test_mediation_server.py
```

---

## 🔒 REST API Endpoints Summary

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| `GET` | `/api/health` | None | Health Check Endpoint |
| `POST` | `/api/process-zip` | `X-API-KEY` | Upload ZIP of resumes, extracts candidates & stores metadata |
| `GET` | `/api/synopses` | None | Returns masked candidate synopses (Privacy Isolated) |
| `GET` | `/api/candidates/<id>/contact` | `X-API-KEY` | Returns full unmasked candidate contact details |
| `POST` | `/api/fulfill-order` | `X-API-KEY` | Processes order fulfillment & emails buyer |
| `GET` | `/api/download-excel` | None | Downloads merged Excel master directory |
| `GET` | `/api/process-status` | None | Polls background batch processing progress |
