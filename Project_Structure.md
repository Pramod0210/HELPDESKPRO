# Project Structure – HelpDeskPro

This document describes the folder structure of the HelpDeskPro project and explains the purpose of each key module.

- RAG systems
- Async background processing
- Local + Docker parity
- Testability and extensibility

---

## Root Directory
```
HelpDeskPro/
│
├── src/                    # Application source code
├── tests/                  # Unit & integration tests
├── ui/                     # Streamlit UI
├── docker-compose.yml      # Multi-service orchestration
├── Dockerfile              # API + worker image
├── requirements.txt        # Python dependencies
├── pyproject.toml          # Package metadata
├── .env                    # Environment configuration
├── README.md               # Setup & usage instructions
├── PROJECT_STRUCTURE.md    # This document
└── WORKFLOW_DESIGN.md      # System workflows & schemas
```

---

## `src/` – Core Application
```
src/
├── main.py
├── api/
├── core/
├── db/
├── ingestion/
├── rag/
├── workers/
├── evaluation/
└── utils/
```

---

## `src/main.py`

**Purpose**
- FastAPI application entry point
- Registers routers, middleware, and lifespan events

---

## `src/api/` – API Layer

Handles all HTTP requests and responses.
```
api/
├── routes/
│   ├── documents.py
│   ├── chat.py
│   └── feedback.py
└── schemas.py
```

### `routes/`
- **documents.py**
  - Upload documents
  - Track ingestion status

- **chat.py**
  - Accept user questions
  - Trigger retrieval + generation

- **feedback.py**
  - Collect user feedback on answers

### `schemas.py`
- Pydantic request/response models
- API contract enforcement

---

##  `src/core/` – Application Core
```
core/
├── config.py
└── celery_app.py
```

### `config.py`
- Centralized configuration
- Switches between **local vs Docker** using `IS_DOCKER`
- Defines DB, Redis, Qdrant, model settings

### `celery_app.py`
- Celery initialization
- Redis broker configuration
- Task discovery

---

##  `src/db/` – Database Layer
```
db/
├── models.py
├── session.py
└── migrations/
```

### `models.py`
- SQLAlchemy models:
  - Document
  - Thread
  - Message
  - Feedback

### `session.py`
- Database session factory
- Engine initialization

---

## `src/ingestion/` – Document Ingestion Pipeline
```
ingestion/
├── loaders.py
├── chunker.py
└── embeddings.py
```

### `loaders.py`
- Reads raw documents
- Supports PDF, TXT (extensible)

### `chunker.py`
- Splits text into overlapping chunks
- Controlled by `CHUNK_SIZE` and `CHUNK_OVERLAP`

### `embeddings.py`
- Calls OpenAI Embeddings API
- Stores vectors + metadata in Qdrant

---

## `src/rag/` – Retrieval-Augmented Generation
```
rag/
├── retriever.py
└── generator.py
```

### `retriever.py`
- Converts user question → embedding
- Performs vector similarity search in Qdrant
- Returns clean text chunks

### `generator.py`
- Builds strict-context prompt
- Calls LLM
- Enforces "answer only from context"

---

## `src/workers/` – Background Jobs
```
workers/
└── embedding_worker.py
```

### `embedding_worker.py`
- Celery task for document ingestion
- Pipeline:
  1. Load document
  2. Chunk text
  3. Generate embeddings
  4. Store vectors
  5. Update document status

---

## `src/evaluation/` – RAG Evaluation
```
evaluation/
└── ragas_eval.py
```

### `ragas_eval.py`
- Runs RAGAS metrics:
  - Faithfulness
  - Context precision
  - Answer relevancy

---

## `src/utils/`

- Shared helpers
- Logging utilities
- Reusable functions

---

## `tests/` – Test Suite
```
tests/
├── test_chat_api.py
├── test_chunker.py
├── test_retriever.py
└── test_generator.py
```

- Pytest-based
- Mocked external dependencies
- Focus on correctness & regressions

---

## `ui/` – Streamlit Interface
```
ui/
└── streamlit_app.py
```

- Document upload
- Chat interface
- API-based communication
- Docker & local compatible

---

## Design Principles

- Separation of concerns
- Async-first ingestion
- Stateless API
- Deterministic RAG responses
- Production-ready structure

---
