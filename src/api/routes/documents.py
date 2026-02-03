import uuid
import shutil
from fastapi import APIRouter, UploadFile, File
from src.db.session import SessionLocal
from src.db.models import Document
from src.workers.embedding_worker import process_document

UPLOAD_DIR = "uploaded_docs"

router = APIRouter()

@router.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    db = SessionLocal()
    doc_id = str(uuid.uuid4())

    file_path = f"{UPLOAD_DIR}/{doc_id}_{file.filename}"

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    document = Document(
        id=doc_id,
        filename=file.filename,
        status="UPLOADED",
    )
    db.add(document)
    db.commit()
    db.close()

    process_document.delay(doc_id, file_path)

    return {
        "document_id": doc_id,
        "status": "UPLOADED",
    }
