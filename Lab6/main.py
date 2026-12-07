from fastapi import Depends, FastAPI, HTTPException, status
from sqlalchemy.orm import Session

from database import Base, SessionLocal, engine
from llm_service import generate_chat_reply
from models import Conversation, Message
from schemas import (
    ChatRequest,
    ChatResponse,
    ConversationCreate,
    ConversationDetailResponse,
    ConversationResponse,
)

Base.metadata.create_all(bind=engine)

app = FastAPI(title="ITA203 - Lab 6: Chatbot LLM & Conversation History")


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def _get_conversation_or_404(conversation_id: int, db: Session) -> Conversation:
    conv = db.query(Conversation).filter(Conversation.id == conversation_id).first()
    if conv is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Conversation {conversation_id} not found",
        )
    return conv


@app.post(
    "/conversations",
    response_model=ConversationResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_conversation(payload: ConversationCreate, db: Session = Depends(get_db)):
    conv = Conversation(title=payload.title)
    db.add(conv)
    db.commit()
    db.refresh(conv)
    return conv


@app.get("/conversations", response_model=list[ConversationResponse])
def list_conversations(db: Session = Depends(get_db)):
    return db.query(Conversation).order_by(Conversation.id.desc()).all()


@app.get("/conversations/{conversation_id}", response_model=ConversationDetailResponse)
def get_conversation_detail(conversation_id: int, db: Session = Depends(get_db)):
    return _get_conversation_or_404(conversation_id, db)


@app.post("/chat/{conversation_id}", response_model=ChatResponse)
def chat(conversation_id: int, payload: ChatRequest, db: Session = Depends(get_db)):
    """
    Luồng xử lý Chatbot:
    1. Kiểm tra conversation tồn tại.
    2. Lưu tin nhắn user vào DB (role="user").
    3. Truy vấn toàn bộ lịch sử tin nhắn của conversation_id.
    4. Gọi LLM API với ngữ cảnh lịch sử.
    5. Lưu phản hồi AI vào DB (role="assistant").
    6. Trả phản hồi cho client.
    """
    _get_conversation_or_404(conversation_id, db)

    user_msg = Message(
        conversation_id=conversation_id,
        role="user",
        content=payload.message,
    )
    db.add(user_msg)
    db.commit()

    history_rows = (
        db.query(Message)
        .filter(Message.conversation_id == conversation_id)
        .order_by(Message.created_at.asc(), Message.id.asc())
        .all()
    )
    history_payload = [{"role": row.role, "content": row.content} for row in history_rows]

    try:
        assistant_reply = generate_chat_reply(history_payload)
    except RuntimeError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        )
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Lỗi khi gọi LLM API: {exc}",
        )

    assistant_msg = Message(
        conversation_id=conversation_id,
        role="assistant",
        content=assistant_reply,
    )
    db.add(assistant_msg)
    db.commit()

    return ChatResponse(
        conversation_id=conversation_id,
        reply=assistant_reply,
        history_count=len(history_payload) + 1,
    )
