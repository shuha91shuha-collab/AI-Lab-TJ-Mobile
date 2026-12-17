from typing import Literal, Optional
from pydantic import BaseModel, Field

Mode = Literal["general", "science", "insurance", "research", "ai_agents", "digitalization", "education"]
Language = Literal["auto", "ru", "tg"]

class ChatRequest(BaseModel):
    user_id: str = Field(min_length=1, max_length=80)
    conversation_id: Optional[str] = Field(default=None, max_length=80)
    mode: Mode = "general"
    language: Language = "auto"
    message: str = Field(min_length=1, max_length=12000)

class ChatResponse(BaseModel):
    conversation_id: str
    reply: str
    mode: Mode
