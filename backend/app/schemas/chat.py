from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any


class ChatMessageRequest(BaseModel):
    message: str
    session_id: Optional[str] = None


class ChatMessageResponse(BaseModel):
    session_id: str
    reply: str
    extracted_data: Dict[str, Any]
    missing_fields: List[str]
    validation_errors: Dict[str, str]
    summary: Optional[str] = None
    ai_insights: List[str] = Field(default_factory=list)
    saved_interaction: Optional[Dict[str, Any]] = None
    refresh_dashboard: bool = False
    confirmed: bool
