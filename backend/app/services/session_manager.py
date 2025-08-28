from typing import Dict, List, Optional
from datetime import datetime, timedelta
import json
import logging
from app.models.schemas import ChatMessage, SessionInfo
from app.core.security import generate_session_id

logger = logging.getLogger(__name__)

class SessionManager:
    def __init__(self):
        # In-memory storage for sessions (in production, use Redis or database)
        self.sessions: Dict[str, Dict] = {}
        self.session_timeout = timedelta(hours=2)
    
    def create_session(self) -> str:
        """Create a new session and return session ID"""
        session_id = generate_session_id()
        
        self.sessions[session_id] = {
            'session_id': session_id,
            'created_at': datetime.utcnow(),
            'last_activity': datetime.utcnow(),
            'messages': [],
            'patient_age': None,
            'context': {}
        }
        
        logger.info(f"Created new session: {session_id}")
        return session_id
    
    def get_session(self, session_id: str) -> Optional[Dict]:
        """Get session data by ID"""
        if session_id not in self.sessions:
            return None
        
        session = self.sessions[session_id]
        
        # Check if session has expired
        if datetime.utcnow() - session['last_activity'] > self.session_timeout:
            self.delete_session(session_id)
            return None
        
        return session
    
    def update_session_activity(self, session_id: str) -> bool:
        """Update last activity timestamp for session"""
        session = self.get_session(session_id)
        if session:
            session['last_activity'] = datetime.utcnow()
            return True
        return False
    
    def add_message_to_session(self, session_id: str, message: ChatMessage) -> bool:
        """Add a message to session history"""
        session = self.get_session(session_id)
        if session:
            session['messages'].append(message.dict())
            session['last_activity'] = datetime.utcnow()
            return True
        return False
    
    def get_session_messages(self, session_id: str, limit: Optional[int] = None) -> List[ChatMessage]:
        """Get messages from session history"""
        session = self.get_session(session_id)
        if not session:
            return []
        
        messages = session['messages']
        if limit:
            messages = messages[-limit:]
        
        return [ChatMessage(**msg) for msg in messages]
    
    def set_patient_age(self, session_id: str, age: int) -> bool:
        """Set patient age for session"""
        session = self.get_session(session_id)
        if session:
            session['patient_age'] = age
            session['last_activity'] = datetime.utcnow()
            return True
        return False
    
    def get_patient_age(self, session_id: str) -> Optional[int]:
        """Get patient age from session"""
        session = self.get_session(session_id)
        if session:
            return session.get('patient_age')
        return None
    
    def delete_session(self, session_id: str) -> bool:
        """Delete a session"""
        if session_id in self.sessions:
            del self.sessions[session_id]
            logger.info(f"Deleted session: {session_id}")
            return True
        return False
    
    def get_session_info(self, session_id: str) -> Optional[SessionInfo]:
        """Get session information"""
        session = self.get_session(session_id)
        if session:
            return SessionInfo(
                session_id=session['session_id'],
                created_at=session['created_at'],
                last_activity=session['last_activity'],
                message_count=len(session['messages'])
            )
        return None
    
    def cleanup_expired_sessions(self) -> int:
        """Clean up expired sessions and return count of deleted sessions"""
        current_time = datetime.utcnow()
        expired_sessions = []
        
        for session_id, session in self.sessions.items():
            if current_time - session['last_activity'] > self.session_timeout:
                expired_sessions.append(session_id)
        
        for session_id in expired_sessions:
            del self.sessions[session_id]
        
        if expired_sessions:
            logger.info(f"Cleaned up {len(expired_sessions)} expired sessions")
        
        return len(expired_sessions)
    
    def get_active_sessions_count(self) -> int:
        """Get count of active sessions"""
        self.cleanup_expired_sessions()  # Clean up first
        return len(self.sessions)
    
    def update_session_context(self, session_id: str, key: str, value: any) -> bool:
        """Update session context with key-value pair"""
        session = self.get_session(session_id)
        if session:
            session['context'][key] = value
            session['last_activity'] = datetime.utcnow()
            return True
        return False
    
    def get_session_context(self, session_id: str, key: str) -> any:
        """Get value from session context"""
        session = self.get_session(session_id)
        if session:
            return session['context'].get(key)
        return None