import uuid
from src.db.session import SessionLocal
from src.db.models import ConversationThread

def get_or_create_thread(thread_id: str | None):
    db = SessionLocal()

    # Try to parse UUID
    try:
        thread_uuid = uuid.UUID(thread_id) if thread_id else None
    except ValueError:
        thread_uuid = None

    if thread_uuid:
        thread = db.query(ConversationThread).filter_by(id=thread_uuid).first()
        if thread:
            db.close()
            return str(thread.id)

    # Create new thread
    new_thread_id = uuid.uuid4()
    thread = ConversationThread(id=new_thread_id)
    db.add(thread)
    db.commit()
    db.close()

    return str(new_thread_id)


def save_message(thread_id, role, content):
    db = SessionLocal()
    msg = Message(thread_id=thread_id, role=role, content=content)
    db.add(msg)
    db.commit()
    db.close()
    return msg
