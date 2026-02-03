from fastapi import APIRouter

router = APIRouter()

@router.post("/")
def submit_feedback():
    return {"message": "Feedback endpoint (coming next)"}
