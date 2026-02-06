# Workflow Design – HelpDeskPro

## State Machine Diagrams

## `Document Ingestion Workflow/`

                    ┌──────────────────┐
                    │   User Upload    │
                    │   (UI/API)       │
                    └────────┬─────────┘
                             │
                             ▼
                    ┌──────────────────┐
                    │  Save File to    │
                    │  Disk & Create   │
                    │  DB Record       │
                    └────────┬─────────┘
                             │
                             ▼
                    ┌──────────────────┐
                    │  Status: PENDING │
                    └────────┬─────────┘
                             │
                             ▼
                    ┌──────────────────┐
                    │  Trigger Celery  │
                    │  Task            │
                    └────────┬─────────┘
                             │
                             ▼
                    ┌──────────────────┐
                    │ Status:          │
                    │ PROCESSING       │
                    └────────┬─────────┘
                             │
                ┌────────────┴────────────┐
                │                         │
                ▼                         ▼
       ┌────────────────┐      ┌─────────────────┐
       │  Extract Text  │      │   Error?        │
       │  from Document │      │   Status: FAILED│
       └────────┬───────┘      └─────────────────┘
                │
                ▼
       ┌────────────────┐
       │  Chunk Text    │
       │  (500 chars,   │
       │   50 overlap)  │
       └────────┬───────┘
                │
                ▼
       ┌────────────────┐
       │  Generate      │
       │  Embeddings    │
       └────────┬───────┘
                │
                ▼
       ┌────────────────┐
       │  Store in      │
       │  PostgreSQL    │
       │  (Chunks)      │
       └────────┬───────┘
                │
                ▼
       ┌────────────────┐
       │  Store in      │
       │  Qdrant        │
       │  (Vectors)     │
       └────────┬───────┘
                │
                ▼
       ┌────────────────┐
       │  Status:       │
       │  COMPLETED     │
       └────────────────┘