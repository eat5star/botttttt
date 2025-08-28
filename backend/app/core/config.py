from pydantic_settings import BaseSettings
from typing import List
import os

class Settings(BaseSettings):
    # API Configuration
    gemini_api_key: str = ""
    secret_key: str = "your-secret-key-change-in-production"
    
    # CORS Configuration
    allowed_origins: List[str] = [
        "http://localhost:3000",
        "https://work-2-sycukgcxyghlvykb.prod-runtime.all-hands.dev"
    ]
    
    # Upload Configuration
    max_file_size: int = 10485760  # 10MB
    upload_dir: str = "./uploads"
    
    # Vector Database Configuration
    chroma_persist_directory: str = "./chroma_db"
    
    # Session Configuration
    session_expire_minutes: int = 60
    
    class Config:
        env_file = ".env"
        case_sensitive = False

settings = Settings()

# Ensure upload directory exists
os.makedirs(settings.upload_dir, exist_ok=True)
os.makedirs(settings.chroma_persist_directory, exist_ok=True)