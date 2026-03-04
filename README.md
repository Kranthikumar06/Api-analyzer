# Universal AI API Analyzer & Strength Evaluator

A unified platform to **validate**, **monitor**, and **evaluate** AI API keys in real time.

## Supported Providers
| Provider | Key Prefix | Features |
|----------|-----------|---------|
| OpenAI | `sk-proj-` / `sk-` | Chat, Vision, Embeddings, TTS, DALL-E |
| Google Gemini | `AIza...` | Multimodal, Long Context |
| Anthropic Claude | `sk-ant-` | Chat, Vision, Complex Reasoning |
| Hugging Face | `hf_` | Open Source Models, Inference API |

---

## Project Structure

```
AIAPI/
├── backend/
│   ├── app/
│   │   ├── main.py              ← FastAPI entry point
│   │   ├── config.py            ← App settings
│   │   ├── models/
│   │   │   └── schemas.py       ← Pydantic request/response models
│   │   ├── services/
│   │   │   ├── api_service.py   ← Central provider dispatcher
│   │   │   ├── openai_service.py
│   │   │   ├── google_service.py
│   │   │   ├── anthropic_service.py
│   │   │   └── huggingface_service.py
│   │   ├── routers/
│   │   │   ├── validate.py      ← POST /api/validate
│   │   │   ├── prompt_test.py   ← POST /api/prompt-test
│   │   │   └── providers.py     ← GET  /api/providers
│   │   └── utils/
│   │       ├── provider_detector.py  ← Key format detection
│   │       └── score_calculator.py   ← Strength Score engine
│   ├── requirements.txt
│   └── start.bat
│
└── frontend/
    ├── src/
    │   ├── components/
    │   │   ├── Navbar.jsx / .css
    │   │   ├── HeroSection.jsx / .css
    │   │   ├── ApiKeyInput.jsx / .css
    │   │   ├── HealthCard.jsx / .css
    │   │   ├── ScoreRing.jsx / .css
    │   │   ├── RateLimitCard.jsx / .css
    │   │   ├── ModelsCard.jsx / .css
    │   │   ├── PromptTester.jsx / .css
    │   │   ├── ErrorBanner.jsx / .css
    │   │   └── LoadingOverlay.jsx / .css
    │   ├── hooks/
    │   │   └── useApiAnalyzer.js
    │   ├── services/
    │   │   └── api.js
    │   ├── App.jsx / App.css
    │   ├── main.jsx
    │   └── index.css
    ├── index.html
    ├── vite.config.js
    └── start.bat
```

---

## Running the Project

### 1. One URL (Recommended)

```bash
cd AIAPI
start.bat
```

This builds the frontend and serves it from FastAPI.

Open: **http://127.0.0.1:8001**  
API Docs: **http://127.0.0.1:8001/docs**

### 2. Separate Dev Servers (Optional)

#### Backend (FastAPI)

```bash
cd backend
# Option A: Use the startup script
start.bat

# Option B: Manual
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8001
```

Backend runs at: **http://127.0.0.1:8001**  
API Docs (Swagger): **http://127.0.0.1:8001/docs**

#### Frontend (React + Vite)

```bash
cd frontend
npm install       # only first time
npm run dev
```

Frontend runs at: **http://localhost:3000**

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/health` | Server health check |
| `GET` | `/api/providers` | List supported providers |
| `POST` | `/api/validate` | Validate API key + full analysis |
| `POST` | `/api/prompt-test` | Test a prompt against provider |

### Example: Validate Key
```bash
curl -X POST http://127.0.0.1:8001/api/validate \
  -H "Content-Type: application/json" \
  -d '{"api_key": "sk-proj-..."}'
```

---

## Strength Score Formula

| Dimension | Weight | Description |
|-----------|--------|-------------|
| Reliability | 30% | Key validity |
| Latency | 25% | Response time score |
| Capability | 25% | Number & type of models |
| Quota | 20% | Rate limit headroom |

**Grade Scale**: A+ (≥90) → A (≥80) → B (≥70) → C (≥60) → D (≥40) → F

---

## Tech Stack

- **Backend**: FastAPI, Python 3.10+, httpx (async HTTP), Pydantic v2
- **Frontend**: React 18, Vite 7, Axios, Vanilla CSS, Recharts, Lucide React
