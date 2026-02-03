import uuid
from fastapi import APIRouter
from pydantic import BaseModel
from src.db.session import SessionLocal
from src.db.models import Feedback, FeedbackType, Escalation
from src.workers.escalation_worker import handle_escalation

router = APIRouter()

class FeedbackRequest(BaseModel):
    message_id: str
    thread_id: str
    rating: FeedbackType
    comment: str | None = None
    sources: list[str] | None = None
    query: str


@router.post("/submit")
def submit_feedback(request: FeedbackRequest):
    db = SessionLocal()

    feedback_id = str(uuid.uuid4())
    feedback = Feedback(
        id=feedback_id,
        message_id=request.message_id,
        thread_id=request.thread_id,
        rating=request.rating,
        comment=request.comment,
        sources=",".join(request.sources or []),
    )

    db.add(feedback)
    db.commit()

    if request.rating == FeedbackType.NOT_HELPFUL:
        escalation = Escalation(
            id=str(uuid.uuid4()),
            feedback_id=feedback_id,
            query=request.query,
        )
        db.add(escalation)
        db.commit()

        handle_escalation.delay(escalation.id, request.query)

    db.close()

    return {"status": "ok"}
