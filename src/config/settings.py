"""Configuration management."""

import os
from pathlib import Path
from typing import Optional
from pydantic_settings import BaseSettings
from dotenv import load_dotenv


# Load environment variables from .env file
load_dotenv()


class Settings(BaseSettings):
    """Application settings."""
    
    # OpenAI Configuration
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    openai_model: str = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    
    # Email Configuration
    brevo_api_key: Optional[str] = os.getenv("BREVO_API_KEY")
    from_email: str = os.getenv("FROM_EMAIL", "noreply@example.com")
    
    # AWS Configuration
    aws_access_key_id: Optional[str] = os.getenv("AWS_ACCESS_KEY_ID")
    aws_secret_access_key: Optional[str] = os.getenv("AWS_SECRET_ACCESS_KEY")
    aws_region: str = os.getenv("AWS_REGION", "us-east-1")
    
    # Database Configuration
    database_url: Optional[str] = os.getenv("DATABASE_URL")
    
    # API Keys for Stock Data
    alpha_vantage_api_key: Optional[str] = os.getenv("ALPHA_VANTAGE_API_KEY")
    finnhub_api_key: Optional[str] = os.getenv("FINNHUB_API_KEY")
    
    # Application Settings
    log_level: str = os.getenv("LOG_LEVEL", "INFO")
    monitoring_interval_minutes: int = int(os.getenv("MONITORING_INTERVAL_MINUTES", "5"))
    
    # SMS Configuration (Optional)
    twilio_account_sid: Optional[str] = os.getenv("TWILIO_ACCOUNT_SID")
    twilio_auth_token: Optional[str] = os.getenv("TWILIO_AUTH_TOKEN")
    twilio_phone_number: Optional[str] = os.getenv("TWILIO_PHONE_NUMBER")
    
    # Push Notifications (Optional)
    firebase_server_key: Optional[str] = os.getenv("FIREBASE_SERVER_KEY")
    onesignal_app_id: Optional[str] = os.getenv("ONESIGNAL_APP_ID")
    onesignal_api_key: Optional[str] = os.getenv("ONESIGNAL_API_KEY")
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings()


def get_settings() -> Settings:
    """Get application settings."""
    return settings
