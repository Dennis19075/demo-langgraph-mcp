"""
Application Configuration
Centralized settings management using Pydantic
"""

from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings"""
    
    # App Settings
    APP_NAME: str = "Weather Agent API"
    VERSION: str = "1.0.0"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True
    
    # Server Settings
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    
    # CORS Settings
    ALLOWED_ORIGINS: list = ["*"]
    
    # Azure OpenAI Settings
    AZURE_OPENAI_API_KEY: Optional[str] = None
    AZURE_OPENAI_ENDPOINT: Optional[str] = None
    AZURE_OPENAI_DEPLOYMENT_NAME: Optional[str] = "gpt-4"
    AZURE_OPENAI_API_VERSION: str = "2024-02-15-preview"
    
    # Alternative OpenAI
    OPENAI_API_KEY: Optional[str] = None
    
    # Satellite Data Sources
    SATELLITE_API_ENDPOINT: Optional[str] = None
    SATELLITE_API_KEY: Optional[str] = None
    SATELLITE_REFRESH_INTERVAL: Optional[int] = 3600
    
    # Radar Data Sources
    RADAR_API_ENDPOINT: Optional[str] = None
    RADAR_API_KEY: Optional[str] = None
    RADAR_REFRESH_INTERVAL: Optional[int] = 300
    
    # Cosmos DB
    COSMOS_DB_ENDPOINT: Optional[str] = None
    COSMOS_DB_KEY: Optional[str] = None
    COSMOS_DB_DATABASE: Optional[str] = None
    COSMOS_DB_CONTAINER: Optional[str] = None
    
    # Agent Configuration
    MAX_RETRIES: Optional[int] = 3
    TIMEOUT_SECONDS: Optional[int] = 30
    MAX_CONVERSATION_HISTORY: Optional[int] = 10
    SESSION_TIMEOUT_MINUTES: Optional[int] = 30
    
    # Rate Limiting
    MAX_REQUESTS_PER_MINUTE: Optional[int] = 60
    MAX_REQUESTS_PER_DAY: Optional[int] = 1000
    
    # Application Insights
    APPLICATIONINSIGHTS_CONNECTION_STRING: Optional[str] = None
    
    # API Security (Optional)
    API_KEY: Optional[str] = None
    
    # Logging
    LOG_LEVEL: str = "INFO"
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# Create global settings instance
settings = Settings()
