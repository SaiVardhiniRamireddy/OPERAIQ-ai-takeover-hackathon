# Business Brain — AI COO Platform

> **Your AI-powered Chief Operating Officer.** Business Brain gives small and medium businesses enterprise-grade operational intelligence — inventory forecasting, invoice OCR, WhatsApp order parsing, fraud detection, and a conversational AI COO that knows your numbers.

---

## Quick Start (Local / SQLite — no Docker needed)

### 1. Clone & Configure

```bash
git clone <repo-url>
cd takeover_hackathon
cp .env.example backend/.env
# Edit backend/.env if you have Gemini/OpenAI API keys (optional)
```

### 2. Backend

```bash
cd backend
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

pip install -r requirements.txt

# Initialize database (SQLite by default)
alembic upgrade head

# Seed with demo data
python scripts/seed_business_brain.py

# Start API server
uvicorn main:app --reload --port 8000
```

### 3. Frontend

```bash
cd frontend
npm install
npm run dev
# Open http://localhost:5173
```

### Demo Credentials (after seeding)

| Role | Email | Password |
|------|-------|----------|
| Admin | admin@demo.com | demo1234 |
| Manager | manager@demo.com | demo1234 |
| Staff | staff@demo.com | demo1234 |

---

## Docker (PostgreSQL + pgvector + Redis)

```bash
cp .env.example .env
# Set your GEMINI_API_KEY, SECRET_KEY in .env
docker compose up --build
# Open http://localhost:5173
```

To run with Celery workers:
```bash
docker compose --profile celery up --build
```

---

## Architecture

```
takeover_hackathon/
├── backend/
│   ├── main.py                    # FastAPI app entry
│   ├── config.py                  # Settings (pydantic-settings)
│   ├── database.py                # SQLAlchemy engine + session
│   ├── alembic/                   # DB migrations
│   ├── app/
│   │   ├── models/                # SQLAlchemy ORM models
│   │   ├── schemas/               # Pydantic v2 request/response models
│   │   ├── api/v1/routes/         # FastAPI route handlers
│   │   ├── core/                  # Security, dependencies (JWT/RBAC)
│   │   └── services/
│   │       ├── ai/                # Orchestrator + RAG pipeline
│   │       ├── mcp/               # MCP tool server
│   │       └── ml/                # ML modules (forecast, fraud, RFM)
│   └── scripts/                   # Seed + maintenance scripts
└── frontend/
    └── src/
        ├── pages/                 # Route-level React components
        ├── components/            # Reusable UI components
        ├── services/              # API + SSE client
        └── styles/                # CSS design system
```

---

## AI COO Capabilities

| Feature | Technology |
|---------|-----------|
| Natural language Q&A | Gemini 1.5 Pro / GPT-4o / Simulation Mode |
| Embedding + RAG | `text-embedding-004` / `text-embedding-3-small` / numpy fallback |
| Tool calling (MCP) | 8 domain tools (sales, inventory, fraud, …) |
| Stock forecasting | Holt-Winters exponential smoothing |
| Sales forecasting | Rolling moving average |
| Fraud detection | Isolation Forest |
| Customer segmentation | RFM clustering |
| Invoice OCR | Tesseract + pytesseract |
| WhatsApp parsing | Regex + sentiment analysis |

---

## Environment Variables

See [`.env.example`](.env.example) for full reference.

Key variables:
- `DATABASE_URL` — SQLite or PostgreSQL connection string
- `GEMINI_API_KEY` — Google Gemini API key (optional)
- `OPENAI_API_KEY` — OpenAI API key (optional fallback)
- `SECRET_KEY` — JWT signing secret (change in production!)

---

## License

MIT
