from fastapi import APIRouter
from pydantic import BaseModel
from src.rag.retriever import retrieve_chunks
from src.rag.generator import generate_answer
from src.rag.prompts import build_prompt
from src.services.enterprise_search import enterprise_search
from src.db.crud import get_or_create_thread, save_message

router = APIRouter()

class ChatRequest(BaseModel):
    question: str
    thread_id: str | None = None



@router.post("/query")
def chat(request: ChatRequest):
    thread_id = get_or_create_thread(request.thread_id)

    chunks = retrieve_chunks(request.question)
    answer = generate_answer(request.question, chunks)

    return {
        "thread_id": thread_id,
        "answer": answer,
        "sources": chunks,
    }
