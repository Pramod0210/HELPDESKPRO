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

# @router.post("/query")
# def chat(request: ChatRequest):
#     thread_id = get_or_create_thread(request.thread_id)

#     save_message(thread_id, "user", request.question)

#     chunks = retrieve_chunks(request.question)

#     if not chunks:
#         answer = enterprise_search(request.question)
#         sources = []
#     else:
#         prompt = build_prompt(chunks, request.question)
#         answer = generate_answer(prompt)
#         sources = list({c["filename"] for c in chunks})

#     msg = save_message(thread_id, "assistant", answer)

#     return {
#         "thread_id": thread_id,
#         "answer": answer,
#         "sources": sources,
#         "message_id": str(msg.id),
#     }

from src.db.crud import get_or_create_thread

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
