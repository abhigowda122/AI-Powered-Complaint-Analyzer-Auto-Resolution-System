"""
Application Configuration
"""

from pydantic_settings import BaseSettings
from typing import List, Optional
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings"""
    
    # App Info
    APP_NAME: str = "AI Complaint Resolution System"
    VERSION: str = "1.0.0"
    DEBUG: bool = True
    
    # API
    API_V1_PREFIX: str = "/api/v1"
    
    # Security
    SECRET_KEY: str = "your-secret-key-change-in-production-09876543210"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24 hours
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    
    # CORS
    ALLOWED_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3000",
    ]
    
    # Database
    MONGODB_URL: str = "mongodb://localhost:27017"
    MONGODB_DB_NAME: str = "complaint_resolution_db"
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    CACHE_EXPIRE_SECONDS: int = 3600
    
    # ML Models
    MODEL_PATH: str = "./ml_models/trained_models"
    DEVICE: str = "cpu"  # "cuda" if GPU available
    
    # Classification Model
    CLASSIFIER_MODEL: str = "bert-base-uncased"
    MAX_LENGTH: int = 512
    
    # Sentiment Model
    SENTIMENT_MODEL: str = "cardiffnlp/twitter-roberta-base-sentiment"
    
    # Categories
    COMPLAINT_CATEGORIES: List[str] = [
        "Electricity",
        "Water Supply",
        "Road & Infrastructure",
        "Delivery Issue",
        "Product Defect",
        "Fraud & Scam",
        "Payment Issue",
        "Service Delay",
        "Customer Support",
        "Refund Request",
        "Quality Issue",
        "Safety Concern",
        "Privacy Violation",
        "Technical Issue",
        "Other"
    ]
    
    # Severity Levels
    SEVERITY_LEVELS: List[str] = ["Low", "Medium", "High", "Critical"]
    
    # Status
    COMPLAINT_STATUS: List[str] = [
        "Submitted",
        "Under Review",
        "In Progress",
        "Resolved",
        "Closed",
        "Rejected"
    ]
    
    # File Upload
    MAX_FILE_SIZE: int = 10 * 1024 * 1024  # 10MB
    ALLOWED_FILE_TYPES: List[str] = [
        "image/jpeg",
        "image/png",
        "image/jpg",
        "audio/wav",
        "audio/mp3",
        "audio/mpeg"
    ]
    UPLOAD_DIR: str = "./uploads"
    
    # Speech to Text
    SPEECH_MODEL: str = "base"  # Whisper model: tiny, base, small, medium, large
    
    # Email Configuration
    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USER: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None
    EMAIL_FROM: str = "noreply@complaintsystem.com"
    
    # WhatsApp (Optional)
    TWILIO_ACCOUNT_SID: Optional[str] = None
    TWILIO_AUTH_TOKEN: Optional[str] = None
    TWILIO_WHATSAPP_NUMBER: Optional[str] = None
    
    # OpenAI (for advanced response generation)
    OPENAI_API_KEY: Optional[str] = None
    
    # Pagination
    DEFAULT_PAGE_SIZE: int = 20
    MAX_PAGE_SIZE: int = 100
    
    # Auto-Resolution
    AUTO_RESOLVE_ENABLED: bool = True
    AUTO_RESPONSE_GENERATION: bool = True
    
    # Fake Detection Threshold
    FAKE_DETECTION_THRESHOLD: float = 0.7
    
    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = 60
    
    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "logs/app.log"
    
    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings"""
    return Settings()


# Create settings instance
settings = get_settings()
