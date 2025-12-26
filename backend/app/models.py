from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class ChatRequest(BaseModel):
    query: str
    chat_id: str

class ChatResponse(BaseModel):
    response: str
    source: str
    urls: Optional[List[str]] = None
    chat_id: str

class UploadResponse(BaseModel):
    message: str
    filename: str
    chunks_count: int

class ClearRequest(BaseModel):
    chat_id: str

class HealthResponse(BaseModel):
    status: str
    timestamp: datetime