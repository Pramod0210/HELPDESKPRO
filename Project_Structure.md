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
├── Project_Structure.md    # This document
└── Workflow_Design.md      # System workflows & schemas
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
├── services/
└── workers/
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
└── routes/
    ├── documents.py
    ├── chat.py
    └── feedback.py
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

Request models are declared inline as Pydantic classes in each route module
(`ChatRequest`, `FeedbackRequest`), keeping the contract next to its handler.

---

##  `src/core/` – Application Core
```
core/
├── config.py
├── celery_app.py
└── logging.py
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
└── crud.py
```

### `models.py`
- SQLAlchemy models:
  - Document
  - ConversationThread
  - Message
  - Feedback
  - Escalation

### `session.py`
- Database session factory
- Engine initialization

### `crud.py`
- Thread get-or-create helpers
- Message persistence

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
├── generator.py
└── prompts.py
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
├── embedding_worker.py
└── escalation_worker.py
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

## `evaluation/` – RAG Evaluation (project root)
```
evaluation/
├── ragas_eval.py
└── sample_eval_data.json
```

### `ragas_eval.py`
- Runs RAGAS metrics:
  - Faithfulness
  - Context precision
  - Answer relevancy

---

## `src/services/` – External Integrations
```
services/
├── enterprise_search.py
└── expert_escalation.py
```

### `enterprise_search.py`
- Fallback response when the knowledge base has no match

### `expert_escalation.py`
- Dispatches escalated queries to the expert review queue
- Currently a stub standing in for a ticketing integration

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
