# HelpDeskPro – AI Helpdesk Assistant (RAG System)

HelpDeskPro is a production-ready Retrieval-Augmented Generation (RAG) system that allows users to upload documents and ask questions that are answered using the uploaded content.

It is designed to run both locally and via Docker with the same codebase.

---

## Key Features

- Document upload & async ingestion
- Vector search using Qdrant
- Context-grounded LLM answers
- Multi-question support (not follow-up dependent)
- Background workers using Celery
- Feedback collection
- Streamlit UI
- Docker-first architecture

---

## System Components

| Component | Technology |
|--------|-----------|
| API | FastAPI |
| Background Jobs | Celery |
| Broker | Redis |
| Vector Store | Qdrant |
| Relational DB | PostgreSQL |
| LLM & Embeddings | OpenAI |
| UI | Streamlit |
| Orchestration | Docker Compose |

---

## Environment Configuration

Create a `.env` file at project root.

### 
```env
OPENAI_API_KEY=sk-xxxx

# ENV MODE
IS_DOCKER=true

#  Database 
DATABASE_URL_LOCAL=postgresql://pramod.kumar@localhost:5432/helpdesk
DATABASE_URL_DOCKER=postgresql://postgres:postgres@postgres:5432/helpdesk

REDIS_URL_LOCAL=redis://localhost:6379/0
REDIS_URL_DOCKER=redis://redis:6379/0

QDRANT_HOST_LOCAL=localhost
QDRANT_HOST_DOCKER=qdrant
QDRANT_PORT=6333

# UI
API_BASE_URL=http://127.0.0.1:8000

```

## Install dependencies

```
uv venv myvenv --python 3.11
source myvenv/bin/activate
uv pip install -r requirements.txt

```

## Steps

```
uvicorn src.main:app --reload

celery -A src.core.celery_app worker --loglevel=info

streamlit run ui/streamlit_app.py

```
## Access

API → http://0.0.0.0:8000

UI → http://0.0.0.0:8501

Qdrant → http://localhost:6333/dashboard


## Docker Build

```
docker compose down -v
docker compose build --no-cache
docker compose up
```

## Architecture

              ┌─────────────┐     ┌──────────────┐     ┌─────────────┐
              │  Streamlit  │────▶│   FastAPI    │────▶│  PostgreSQL │
              │     UI      │     │   Backend    │     │             │
              └─────────────┘     └──────────────┘     └─────────────┘
                                   │
                                   ├──────────────▶┌─────────────┐
                                   │               │   Qdrant    │
                                   │               │  Vector DB  │
                                   │               └─────────────┘
                                   │
                                   ├──────────────▶┌─────────────┐
                                   │               │    Redis    │
                                   │               │             │
                                   │               └─────────────┘
                                   │
                                   ▼
                            ┌──────────────┐
                            │    Celery    │
                            │   Workers    │
                            └──────────────┘
                            