from src.core.celery_app import celery_app
from src.services.expert_escalation import escalate_to_expert
from src.db.session import SessionLocal
from src.db.models import Escalation

@celery_app.task(name="src.workers.escalation_worker.handle_escalation")
def handle_escalation(escalation_id: str, query: str):
    db = SessionLocal()
    try:
        escalate_to_expert(query)

        escalation = db.query(Escalation).filter_by(id=escalation_id).first()
        if escalation:
            escalation.status = "SENT"
            db.commit()
    finally:
        db.close()
