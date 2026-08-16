# HelpDeskPro — AI Helpdesk Assistant (RAG)

A production-shaped Retrieval-Augmented Generation service for internal support teams. Users upload knowledge documents (PDF / DOCX / Markdown); the system ingests them asynchronously, embeds them into a vector store, and answers questions grounded strictly in that content — with source chunks returned alongside every answer.

Negative feedback on an answer automatically opens an **escalation** record and dispatches it to a background expert-review queue, so unanswered questions become tracked work instead of dead ends.

The same codebase runs locally or fully containerized, selected by a single environment flag.

---

## Why this project

Most RAG demos are a single script. This one is built the way a service that has to survive contact with real users is built:

- **Ingestion is async.** Uploads return immediately with a `document_id`; chunking and embedding happen in a Celery worker, so a 200-page PDF never blocks the API.
- **Answers are grounded, and admit ignorance.** The generator is given only retrieved context and returns `"I don't know."` when the context does not support an answer — rather than hallucinating fluently.
- **Retrieval degrades gracefully.** A similarity floor filters weak matches, with a top-k fallback so a slightly-off question still gets its best available context instead of nothing.
- **Failure is a first-class state.** Documents move through `UPLOADED → PROCESSING → READY | FAILED`; a thumbs-down becomes a persisted `Escalation` row with its own lifecycle.
- **Quality is measured, not asserted.** A RAGAS harness scores faithfulness, answer relevancy, and context precision/recall against a labelled evaluation set.

---

## Architecture

```
┌─────────────┐        ┌──────────────┐        ┌─────────────┐
│  Streamlit  │───────▶│   FastAPI    │───────▶│ PostgreSQL  │
│     UI      │◀───────│   Backend    │        │  metadata   │
└─────────────┘        └──────┬───────┘        └─────────────┘
                              │
                    ┌─────────┼─────────┐
                    ▼         ▼         ▼
             ┌──────────┐ ┌───────┐ ┌────────┐
             │  Qdrant  │ │ Redis │ │ OpenAI │
             │ vectors  │ │ broker│ │  LLM   │
             └──────────┘ └───┬───┘ └────────┘
                              │
                      ┌───────▼────────┐
                      │ Celery workers │
                      │  ingest │ esc. │
                      └────────────────┘
```

**Request path — asking a question**

`question` → embed → Qdrant cosine search (top-k 12, score > 0.45) → context assembly → LLM with a strict grounding prompt → `{ thread_id, answer, sources }`

**Ingestion path — uploading a document**

`upload` → persist file + `Document` row → enqueue Celery task → load (PDF/DOCX/MD) → heading-aware chunking with sliding-window overflow → batch embeddings → upsert to Qdrant → mark `READY`

**Escalation path — a bad answer**

`NOT_HELPFUL` feedback → persist `Feedback` → create `Escalation` → enqueue Celery task → dispatch to expert queue → mark `SENT`

---

## Stack

| Layer | Choice | Why |
|---|---|---|
| API | FastAPI | Async-native, typed request/response via Pydantic |
| Background jobs | Celery | Ingestion and escalation must outlive the HTTP request |
| Broker / result store | Redis | Low-latency queue for both worker types |
| Vector store | Qdrant | Cosine search with payload filtering, runs as a container |
| Relational store | PostgreSQL | Documents, threads, messages, feedback, escalations |
| LLM | OpenAI `gpt-4o-mini` | Cost-efficient for grounded extraction and synthesis |
| Embeddings | OpenAI `text-embedding-3-large` | High retrieval quality on technical documents |
| UI | Streamlit | Upload + chat + feedback in one operable surface |
| Evaluation | RAGAS | Faithfulness / relevancy / context precision & recall |
| Orchestration | Docker Compose | Six services, one command |

---

## Chunking strategy

Naive fixed-size splitting cuts through the middle of procedures, which is exactly where support answers live. [`src/ingestion/chunker.py`](src/ingestion/chunker.py) instead:

1. Normalizes whitespace and line endings.
2. Splits on document headings so each section starts as one semantic unit.
3. Keeps short sections **intact** rather than padding or merging them.
4. Applies a sliding window (400 words, 50-word overlap) *only* to sections that exceed the budget, so overlap is spent where continuity actually matters.

Each chunk carries its `section_index`, so a retrieved fragment can be traced back to its position in the source document.

---

## API

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/health` | Liveness probe |
| `POST` | `/documents/upload` | Multipart upload; returns `document_id`, queues ingestion |
| `POST` | `/chat/query` | `{ question, thread_id? }` → grounded answer + source chunks |
| `POST` | `/feedback/submit` | Rating + comment; `NOT_HELPFUL` triggers escalation |

Interactive OpenAPI docs at `http://localhost:8000/docs`.

```bash
curl -X POST http://localhost:8000/documents/upload \
  -F "file=@samples/MemP.pdf"

curl -X POST http://localhost:8000/chat/query \
  -H "Content-Type: application/json" \
  -d '{"question": "What is the retention policy?"}'
```

---

## Configuration

Create a `.env` in the project root. `IS_DOCKER` selects between the `_LOCAL` and `_DOCKER` variants of each connection string — the single switch that lets one codebase run in both environments.

```env
OPENAI_API_KEY=sk-your-key-here

# false = run services on localhost, true = run inside Docker Compose
IS_DOCKER=false

DATABASE_URL_LOCAL=postgresql://postgres:postgres@localhost:5432/helpdesk
DATABASE_URL_DOCKER=postgresql://postgres:postgres@postgres:5432/helpdesk

REDIS_URL_LOCAL=redis://localhost:6379/0
REDIS_URL_DOCKER=redis://redis:6379/0

QDRANT_HOST_LOCAL=localhost
QDRANT_HOST_DOCKER=qdrant
QDRANT_PORT=6333

API_BASE_URL=http://127.0.0.1:8000
```

Required variables are asserted at import time in [`src/core/config.py`](src/core/config.py) — the app fails on startup with a named variable rather than at first request with a connection error.

---

## Run with Docker

Brings up all six services — API, worker, UI, PostgreSQL, Redis, Qdrant:

```bash
docker compose up --build
```

| Service | URL |
|---|---|
| UI | http://localhost:8501 |
| API docs | http://localhost:8000/docs |
| Qdrant dashboard | http://localhost:6333/dashboard |

## Run locally

Requires PostgreSQL, Redis, and Qdrant reachable on localhost, and `IS_DOCKER=false`.

```bash
uv venv myvenv --python 3.11
source myvenv/bin/activate
uv pip install -r requirements.txt
mkdir -p uploaded_docs
```

Then in three terminals:

```bash
uvicorn src.main:app --reload
celery -A src.core.celery_app worker --loglevel=info
streamlit run ui/streamlit_app.py
```

---

## Tests

```bash
pytest -q
pytest --cov=src --cov-report=term-missing
```

The suite covers chunk shape and metadata, retriever scoring and payload extraction, generator output handling, and the `/chat/query` contract. OpenAI and Qdrant are mocked throughout, so no API spend is involved. `test_chat_api.py` still needs a reachable PostgreSQL instance, since thread creation writes to the database.

## Evaluation

```bash
python evaluation/ragas_eval.py
```

Runs each question in `evaluation/sample_eval_data.json` through the live retrieve → generate path and scores the results with RAGAS on faithfulness, answer relevancy, context precision, and context recall. This calls the OpenAI API and costs tokens.

---

## Repository layout

```
src/
├── main.py                    FastAPI app, router registration
├── api/routes/                documents · chat · feedback
├── core/                      config (local/Docker switch), Celery app, logging
├── db/                        SQLAlchemy models, session factory, CRUD
├── ingestion/                 loaders · chunker · embeddings
├── rag/                       retriever · generator · prompts
├── services/                  enterprise search fallback, expert escalation
└── workers/                   embedding_worker · escalation_worker
ui/                            Streamlit app
tests/                         pytest suite (external services mocked)
evaluation/                    RAGAS harness + labelled eval set
samples/                       example document for the upload flow
```

Deeper notes: [Project_Structure.md](Project_Structure.md) · [Workflow_Design.md](Workflow_Design.md)

---

## Known limitations

Honest notes on where this stops short of production:

- **Qdrant point IDs collide across documents.** `store_embeddings` assigns IDs by chunk index (`0..n`), so ingesting a second document overwrites the first document's vectors. A UUID or `(document_id, chunk_index)` composite ID is the fix.
- **Chat turns are not persisted.** A thread is created per conversation, but `save_message` is not yet wired into the chat route — so answers are not replayable server-side and follow-up questions carry no history.
- **The expert escalation queue is a stub.** [`expert_escalation.py`](src/services/expert_escalation.py) logs and sleeps in place of a real ticketing integration; the surrounding lifecycle (persist → enqueue → mark `SENT`) is real.
- **Schema is created via `create_all`.** Fine for a single-node deployment, but a migration tool (Alembic) is needed before schema changes ship safely.
- **No authentication.** Every endpoint is open; an API key or OIDC layer is required before this faces users.

---

## License

MIT — see [LICENSE](LICENSE).
