import uuid
from fastapi import APIRouter
from pydantic import BaseModel
from src.db.session import SessionLocal
from src.db.models import Feedback, FeedbackType, Escalation
from src.workers.escalation_worker import handle_escalation

from uuid import UUID
from typing import Optional

router = APIRouter()


class FeedbackRequest(BaseModel):
    message_id: Optional[str] = None
    thread_id: Optional[str] = None
    rating: FeedbackType
    comment: str | None = None
    sources: list[str] | None = None
    query: str



@router.post("/submit")
def submit_feedback(request: FeedbackRequest):
    db = SessionLocal()

    def safe_uuid(value: str | None) -> uuid.UUID:
        try:
            return uuid.UUID(value) if value else uuid.uuid4()
        except ValueError:
            return uuid.uuid4()

    feedback = Feedback(
        id=uuid.uuid4(),
        message_id=safe_uuid(request.message_id),
        thread_id=safe_uuid(request.thread_id),
        rating=request.rating,
        comment=request.comment,
        sources=",".join(request.sources or []),
    )

    db.add(feedback)
    db.commit()

    if request.rating == FeedbackType.NOT_HELPFUL:
        escalation = Escalation(
            id=uuid.uuid4(),
            feedback_id=feedback.id,
            query=request.query,
        )
        db.add(escalation)
        db.commit()

        handle_escalation.delay(str(escalation.id), request.query)

    db.close()

    return {"status": "ok"}
