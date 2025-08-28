from typing import Dict, List, Optional
import logging
from app.services.vector_store import VectorStore
from app.services.gemini_service import GeminiService
from app.services.session_manager import SessionManager
from app.models.schemas import ChatRequest, ChatResponse, ChatMessage

logger = logging.getLogger(__name__)

class ChatbotService:
    def __init__(self):
        self.vector_store = VectorStore()
        self.gemini_service = GeminiService()
        self.session_manager = SessionManager()
    
    def process_chat_request(self, request: ChatRequest) -> ChatResponse:
        """Process a chat request and return response"""
        try:
            # Get or create session
            session_id = request.session_id
            if not session_id or not self.session_manager.get_session(session_id):
                session_id = self.session_manager.create_session()
            
            # Update patient age if provided
            if request.patient_age is not None:
                self.session_manager.set_patient_age(session_id, request.patient_age)
            
            # Get patient age from session
            patient_age = self.session_manager.get_patient_age(session_id)
            
            # Add user message to session
            user_message = ChatMessage(role="user", content=request.message)
            self.session_manager.add_message_to_session(session_id, user_message)
            
            # Search for relevant documents
            relevant_docs = self.vector_store.search_documents(request.message, n_results=5)
            
            # Generate response
            if relevant_docs:
                # Try AI response first, fallback to document content if AI unavailable
                ai_response = self.gemini_service.generate_context_aware_response(
                    request.message, relevant_docs, patient_age
                )
                
                if ai_response.get('is_fallback', False) and "AI service is currently unavailable" in ai_response['response']:
                    # AI is unavailable, use document content directly
                    response_text = self._create_document_based_response(request.message, relevant_docs)
                    sources = list(set([doc['source'] for doc in relevant_docs]))
                    is_fallback = False
                else:
                    response_text = ai_response['response']
                    sources = ai_response.get('sources', [])
                    is_fallback = ai_response.get('is_fallback', False)
            else:
                # Use fallback AI response
                ai_response = self.gemini_service.generate_response(
                    request.message, patient_age=patient_age
                )
                response_text = ai_response['response']
                sources = []
                is_fallback = True
            
            # Create response
            chat_response = ChatResponse(
                response=response_text,
                sources=sources,
                session_id=session_id,
                is_fallback=is_fallback
            )
            
            # Add assistant message to session
            assistant_message = ChatMessage(
                role="assistant", 
                content=response_text,
                sources=sources
            )
            self.session_manager.add_message_to_session(session_id, assistant_message)
            
            # Update session activity
            self.session_manager.update_session_activity(session_id)
            
            return chat_response
            
        except Exception as e:
            logger.error(f"Error processing chat request: {str(e)}")
            
            # Create error session if needed
            if not session_id:
                session_id = self.session_manager.create_session()
            
            return ChatResponse(
                response="I apologize, but I'm experiencing technical difficulties. Please try again later or consult with a healthcare professional.",
                sources=[],
                session_id=session_id,
                is_fallback=True
            )
    
    def get_conversation_history(self, session_id: str, limit: Optional[int] = 10) -> List[ChatMessage]:
        """Get conversation history for a session"""
        return self.session_manager.get_session_messages(session_id, limit)
    
    def clear_conversation(self, session_id: str) -> bool:
        """Clear conversation history for a session"""
        return self.session_manager.delete_session(session_id)
    
    def get_service_stats(self) -> Dict[str, any]:
        """Get service statistics"""
        vector_stats = self.vector_store.get_collection_stats()
        gemini_health = self.gemini_service.check_service_health()
        active_sessions = self.session_manager.get_active_sessions_count()
        
        return {
            'vector_store': vector_stats,
            'ai_service': gemini_health,
            'active_sessions': active_sessions,
            'status': 'operational' if gemini_health['status'] == 'healthy' else 'degraded'
        }
    
    def add_knowledge_base(self, chunks: List[Dict[str, any]]) -> bool:
        """Add documents to the knowledge base"""
        return self.vector_store.add_documents(chunks)
    
    def remove_knowledge_source(self, source: str) -> bool:
        """Remove all documents from a specific source"""
        return self.vector_store.delete_documents_by_source(source)
    
    def _create_document_based_response(self, query: str, relevant_docs: List[Dict]) -> str:
        """Create a response based on document content when AI is unavailable"""
        if not relevant_docs:
            return "I couldn't find relevant information in the uploaded documents."
        
        # Combine relevant document content
        content_parts = []
        for doc in relevant_docs[:3]:  # Use top 3 most relevant documents
            content_parts.append(doc['content'])
        
        combined_content = "\n\n".join(content_parts)
        
        # Create a simple response based on the content
        response = f"Based on the uploaded healthcare documents, here's the relevant information:\n\n{combined_content}"
        
        return response