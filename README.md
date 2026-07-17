# AI Resume Analyzer & Interview Assistant

A full-stack web application that lets users upload their resume, receive AI-powered analysis and feedback, and generate role-specific interview questions to prepare with.

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | React.js, Tailwind CSS, Axios |
| Backend | Python, FastAPI |
| Database | MongoDB (via Beanie ODM) |
| AI Integration | Anthropic Claude API |

## Project Structure

```
resume-analyzer/
├── backend/           # FastAPI backend
│   ├── app/
│   │   ├── core/       # config, security (JWT/hashing), DB init, auth dependency
│   │   ├── models/     # Beanie documents (User, Resume, Analysis, InterviewSet)
│   │   ├── routers/     # auth, resume, analysis, interview, dashboard
│   │   ├── services/    # llm_service.py (Claude integration), pdf_parser.py
│   │   └── schemas/     # request/response Pydantic schemas
│   ├── requirements.txt
│   └── .env.example
├── frontend/          # React frontend
└── docs/
    ├── API.md
    └── DB_SCHEMA.md
```

## Prerequisites

- Python 3.11+
- Node.js 18+
- A running MongoDB instance (local `mongod`, or a free [MongoDB Atlas](https://www.mongodb.com/atlas) cluster)
- An [Anthropic API key](https://console.anthropic.com)

## Backend Setup

```bash
cd backend
python3 -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env
# Edit .env: set MONGO_URI and ANTHROPIC_API_KEY

uvicorn app.main:app --reload --port 8000
```

The API will be available at `http://localhost:8000`. Interactive API docs (Swagger UI) are auto-generated at `http://localhost:8000/docs`.

## Frontend Setup

```bash
cd frontend
npm install

cp .env.example .env
# Edit .env: set VITE_API_BASE_URL if not using the default

npm run dev
```

The app will be available at `http://localhost:5173`.

## Environment Variables

See `backend/.env.example` for the full list. Key variables:

| Variable | Description |
|---|---|
| `MONGO_URI` | MongoDB connection string |
| `JWT_SECRET` | Secret used to sign auth tokens — use a long random string |
| `ANTHROPIC_API_KEY` | Your Anthropic API key |
| `LLM_MODEL` | Claude model identifier (defaults to `claude-sonnet-4-6`) |

**Never commit your `.env` file.** It's already excluded via `.gitignore`.

## API Documentation

See [`docs/API.md`](docs/API.md) for the full endpoint reference, or run the backend and visit `/docs` for interactive Swagger docs.

## Database Schema

See [`docs/DB_SCHEMA.md`](docs/DB_SCHEMA.md) for collection schemas and relationships.

## Core Modules

1. **Authentication** — Register/login with JWT-based protected routes
2. **Resume Upload** — PDF upload, storage, and text extraction
3. **AI Resume Analysis** — Skill extraction, experience summary, strengths, gaps, improvement suggestions
4. **Interview Assistant** — Role-specific interview questions (Easy/Medium/Hard) with model answers/hints
5. **Dashboard** — Aggregated view of resume score, skills, gaps, and generated questions

## AI Provider

This project uses the Anthropic Claude API by default. The AI integration is abstracted in `backend/app/services/llm_service.py` — swapping to a different provider only requires changes to that one file.
