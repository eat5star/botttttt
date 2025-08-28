import re
from typing import Optional, List, Dict, Any
from fastapi import HTTPException
import logging

logger = logging.getLogger(__name__)

def validate_message_content(message: str) -> str:
    """Validate and sanitize message content"""
    if not message or not message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty")
    
    # Remove excessive whitespace
    message = re.sub(r'\s+', ' ', message.strip())
    
    # Check length
    if len(message) > 1000:
        raise HTTPException(status_code=400, detail="Message too long (max 1000 characters)")
    
    # Basic content filtering (can be expanded)
    prohibited_patterns = [
        r'<script[^>]*>.*?</script>',  # Script tags
        r'javascript:',  # JavaScript URLs
        r'on\w+\s*=',  # Event handlers
    ]
    
    for pattern in prohibited_patterns:
        if re.search(pattern, message, re.IGNORECASE):
            raise HTTPException(status_code=400, detail="Message contains prohibited content")
    
    return message

def validate_patient_age(age: Optional[int]) -> Optional[int]:
    """Validate patient age"""
    if age is None:
        return None
    
    if not isinstance(age, int):
        raise HTTPException(status_code=400, detail="Age must be an integer")
    
    if age < 0 or age > 150:
        raise HTTPException(status_code=400, detail="Age must be between 0 and 150")
    
    return age

def validate_session_id(session_id: Optional[str]) -> Optional[str]:
    """Validate session ID format"""
    if session_id is None:
        return None
    
    # UUID format validation
    uuid_pattern = r'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'
    if not re.match(uuid_pattern, session_id, re.IGNORECASE):
        raise HTTPException(status_code=400, detail="Invalid session ID format")
    
    return session_id

def validate_file_upload(filename: str, file_size: int, max_size: int) -> None:
    """Validate file upload parameters"""
    if not filename:
        raise HTTPException(status_code=400, detail="Filename cannot be empty")
    
    # Check file extension
    if not filename.lower().endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")
    
    # Check file size
    if file_size > max_size:
        raise HTTPException(
            status_code=400, 
            detail=f"File size ({file_size} bytes) exceeds maximum allowed size ({max_size} bytes)"
        )
    
    # Check filename for security
    dangerous_chars = ['..', '/', '\\', '<', '>', ':', '"', '|', '?', '*']
    for char in dangerous_chars:
        if char in filename:
            raise HTTPException(status_code=400, detail="Filename contains invalid characters")

def sanitize_filename(filename: str) -> str:
    """Sanitize filename for safe storage"""
    # Remove or replace dangerous characters
    filename = re.sub(r'[<>:"/\\|?*]', '_', filename)
    
    # Remove leading/trailing dots and spaces
    filename = filename.strip('. ')
    
    # Ensure filename is not empty
    if not filename:
        filename = "unnamed_file.pdf"
    
    return filename

def validate_search_query(query: str) -> str:
    """Validate search query"""
    if not query or not query.strip():
        raise HTTPException(status_code=400, detail="Search query cannot be empty")
    
    query = query.strip()
    
    if len(query) > 500:
        raise HTTPException(status_code=400, detail="Search query too long (max 500 characters)")
    
    return query

def log_security_event(event_type: str, details: Dict[str, Any], severity: str = "INFO") -> None:
    """Log security-related events"""
    log_message = f"SECURITY_EVENT: {event_type} - {details}"
    
    if severity.upper() == "ERROR":
        logger.error(log_message)
    elif severity.upper() == "WARNING":
        logger.warning(log_message)
    else:
        logger.info(log_message)