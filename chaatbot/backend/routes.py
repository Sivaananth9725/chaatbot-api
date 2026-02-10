from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from schemas import ChatRequest, ChatResponse
from services import generate_ai_response
from database import SessionLocal
from models import ChatLog

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest, db: Session = Depends(get_db)):
    ai_response = generate_ai_response(
        req.prompt,
        req.document
    )

    log = ChatLog(
        prompt=req.prompt,
        response=ai_response
    )
    db.add(log)
    db.commit()

    return {"response": ai_response}
