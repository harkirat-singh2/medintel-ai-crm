from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db, get_current_user
from app.schemas.chat import ChatMessageRequest, ChatMessageResponse
from app.services.chat_service import ChatService
from app.models.user import User

router = APIRouter(prefix="/chat", tags=["Conversational AI CRM Assistant"])


@router.post("/message", response_model=ChatMessageResponse)
async def chat_message(
    payload: ChatMessageRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    chat_service = ChatService(db)
    return await chat_service.process_chat_message(
        user_id=current_user.id,
        message_text=payload.message,
        session_id=payload.session_id,
    )
