from fastapi import APIRouter, HTTPException, Depends
from typing import List, Optional
import logging
from app.models.schemas import ChatRequest, ChatResponse, ChatMessage, SessionInfo, ErrorResponse
from app.services.chatbot_service import ChatbotService

logger = logging.getLogger(__name__)
router = APIRouter()

# Global chatbot service instance
chatbot_service = ChatbotService()

def get_chatbot_service() -> ChatbotService:
    return chatbot_service

@router.post("/chat", response_model=ChatResponse)
async def chat_endpoint(
    request: ChatRequest,
    service: ChatbotService = Depends(get_chatbot_service)
):
    """Main chat endpoint for processing user messages"""
    try:
        response = service.process_chat_request(request)
        return response
    except Exception as e:
        logger.error(f"Error in chat endpoint: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )

@router.get("/chat/history/{session_id}", response_model=List[ChatMessage])
async def get_chat_history(
    session_id: str,
    limit: Optional[int] = 10,
    service: ChatbotService = Depends(get_chatbot_service)
):
    """Get conversation history for a session"""
    try:
        history = service.get_conversation_history(session_id, limit)
        return history
    except Exception as e:
        logger.error(f"Error getting chat history: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Error retrieving chat history: {str(e)}"
        )

@router.delete("/chat/session/{session_id}")
async def clear_session(
    session_id: str,
    service: ChatbotService = Depends(get_chatbot_service)
):
    """Clear conversation history for a session"""
    try:
        success = service.clear_conversation(session_id)
        if success:
            return {"message": "Session cleared successfully"}
        else:
            raise HTTPException(
                status_code=404,
                detail="Session not found"
            )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error clearing session: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Error clearing session: {str(e)}"
        )

@router.get("/chat/stats")
async def get_service_stats(
    service: ChatbotService = Depends(get_chatbot_service)
):
    """Get service statistics and health information"""
    try:
        stats = service.get_service_stats()
        return stats
    except Exception as e:
        logger.error(f"Error getting service stats: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Error retrieving service stats: {str(e)}"
        )