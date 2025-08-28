from pydantic import BaseModel, Field, validator
from typing import List, Optional, Dict, Any
from datetime import datetime

class ChatMessage(BaseModel):
    role: str = Field(..., description="Role of the message sender (user/assistant)")
    content: str = Field(..., description="Content of the message")
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    sources: Optional[List[str]] = Field(default=None, description="Sources for the response")

class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=1000, description="User's message")
    patient_age: Optional[int] = Field(None, ge=0, le=150, description="Patient's age")
    session_id: Optional[str] = Field(None, description="Session ID for conversation continuity")
    
    @validator('message')
    def validate_message(cls, v):
        if not v.strip():
            raise ValueError('Message cannot be empty')
        return v.strip()

class ChatResponse(BaseModel):
    response: str = Field(..., description="Chatbot's response")
    sources: List[str] = Field(default_factory=list, description="Sources used for the response")
    session_id: str = Field(..., description="Session ID")
    disclaimer: str = Field(default="This information is for educational purposes only and should not replace professional medical advice.")
    is_fallback: bool = Field(default=False, description="Whether this response came from AI fallback")

class FileUploadResponse(BaseModel):
    filename: str = Field(..., description="Name of the uploaded file")
    file_id: str = Field(..., description="Unique identifier for the file")
    message: str = Field(..., description="Upload status message")
    pages_processed: int = Field(..., description="Number of pages processed")

class SessionInfo(BaseModel):
    session_id: str = Field(..., description="Session identifier")
    created_at: datetime = Field(..., description="Session creation time")
    last_activity: datetime = Field(..., description="Last activity timestamp")
    message_count: int = Field(default=0, description="Number of messages in session")

class ErrorResponse(BaseModel):
    error: str = Field(..., description="Error message")
    detail: Optional[str] = Field(None, description="Detailed error information")
    code: Optional[str] = Field(None, description="Error code")

class HealthCheck(BaseModel):
    status: str = Field(default="healthy")
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    version: str = Field(default="1.0.0")