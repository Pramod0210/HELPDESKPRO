# Workflow Design – HelpDeskPro

## `State Machine Diagrams`

### Document Ingestion Workflow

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


### RAG Query Workflow


                    ┌──────────────────┐
                    │  User Query      │
                    │  (Text Input)    │
                    └────────┬─────────┘
                             │
                             ▼
                    ┌──────────────────┐
                    │  Create/Load     │
                    │  Thread          │
                    └────────┬─────────┘
                             │
                             ▼
                    ┌──────────────────┐
                    │  Load Previous   │
                    │  Messages        │
                    │                  │
                    └────────┬─────────┘
                             │
                             ▼
                    ┌──────────────────┐
                    │  Generate Query  │
                    │  Embedding       │
                    └────────┬─────────┘
                             │
                             ▼
                    ┌──────────────────┐
                    │  Search Qdrant   │
                    │  (Top-K=5)       │
                    └────────┬─────────┘
                             │
                ┌────────────┴────────────┐
                │                         │
                ▼                         ▼
       ┌────────────────┐      ┌─────────────────┐
       │  Results >     │      │  Fallback to    │
       │  Threshold     │      │  External Search│
       └────────┬───────┘      └────────┬────────┘
                │                       │
                └───────────┬───────────┘
                            │
                            ▼
                   ┌────────────────┐
                   │  Retrieve      │
                   │  Chunk Text    │
                   │  from DB       │
                   └────────┬───────┘
                            │
                            ▼
                   ┌────────────────┐
                   │  Build Context │
                   │  + History     │
                   └────────┬───────┘
                            │
                            ▼
                   ┌────────────────┐
                   │  Call LLM      │
                   │  (OpenAI)      │
                   └────────┬───────┘
                            │
                            ▼
                   ┌────────────────┐
                   │  Store Query   │
                   │  & Response    │
                   └────────┬───────┘
                            │
                            ▼
                   ┌────────────────┐
                   │  Return to     │
                   │  User          │
                   └────────────────┘


### Feedback & Escalation Workflow

                    ┌──────────────────┐
                    │  User Provides   │
                    │  Feedback        │
                    └────────┬─────────┘
                             │
                             ▼
                    ┌──────────────────┐
                    │  Store Feedback  │
                    │  in Database     │
                    └────────┬─────────┘
                             │
                ┌────────────┴────────────┐
                │                         │
                ▼                         ▼
       ┌────────────────┐      ┌─────────────────┐
       │  HELPFUL?      │      │  NOT_HELPFUL?   │
       │  Done          │      │                 │
       └────────────────┘      └────────┬────────┘
                                        │
                                        ▼
                               ┌────────────────┐
                               │  Trigger Celery│
                               │  Escalation    │
                               │  Task          │
                               └────────┬───────┘
                                        │
                                        ▼
                               ┌────────────────┐
                               │  Prepare       │
                               │  Escalation    │
                               │  Data          │
                               └────────┬───────┘
                                        │
                                        ▼
                               ┌────────────────┐
                               │  Call External │
                               │  Escalation API│
                               └────────┬───────┘
                                        │
                           ┌────────────┴────────────┐
                           │                         │
                           ▼                         ▼
                  ┌────────────────┐      ┌─────────────────┐
                  │  Success?      │      │  Failure?       │
                  │  Mark Escalated│      │  Retry/Log      │
                  └────────────────┘      └─────────────────┘