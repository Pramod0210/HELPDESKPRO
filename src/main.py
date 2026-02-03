from fastapi import FastAPI
from src.db.session import engine
from src.db.models import Base

# Routers (will be implemented in later steps)
from src.api.routes import documents, chat, feedback

Base.metadata.create_all(bind=engine)

app = FastAPI(title="HelpDeskPro – GenAI RAG")

app.include_router(documents.router, prefix="/documents", tags=["Documents"])
app.include_router(chat.router, prefix="/chat", tags=["Chat"])
app.include_router(feedback.router, prefix="/feedback", tags=["Feedback"])

@app.get("/health")
def health():
    return {"status": "ok"}
