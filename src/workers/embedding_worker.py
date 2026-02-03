from src.core.celery_app import celery_app
from src.ingestion.loaders import load_document
from src.ingestion.chunker import chunk_text
from src.ingestion.embeddings import store_embeddings
from src.db.session import SessionLocal
from src.db.models import Document

@celery_app.task(name="src.workers.embedding_worker.process_document")
def process_document(document_id: str, file_path: str):
    db = SessionLocal()

    try:
        doc = db.query(Document).filter(Document.id == document_id).first()
        if not doc:
            return

        doc.status = "PROCESSING"
        db.commit()

        text = load_document(file_path)
        chunks = chunk_text(text)

        store_embeddings(
            chunks,
            metadata={
                "document_id": document_id,
                "filename": doc.filename,
            },
        )

        doc.status = "READY"
        db.commit()

    except Exception as e:
        doc.status = "FAILED"
        db.commit()
        raise e
    finally:
        db.close()
