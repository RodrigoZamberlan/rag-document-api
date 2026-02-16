import os
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional

# Find .env file - check project root first, then backend directory
BASE_DIR = Path(__file__).resolve().parent.parent  # backend/
ENV_FILE = BASE_DIR / ".env"


class Settings(BaseSettings):
    """Application configuration settings."""
    
    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
    )
    
    # OpenAI Configuration
    OPENAI_API_KEY: str
    
    # Chroma Database Configuration
    CHROMA_DB_PATH: str = "./chroma_db"
    
    # Embedding Model Configuration
    EMBEDDING_MODEL: str = "text-embedding-3-small"
    
    # LLM Model Configuration
    LLM_MODEL: str = "gpt-4o-mini"
    
    # Document Chunking Configuration
    CHUNK_SIZE: int = 1000
    CHUNK_OVERLAP: int = 200
    
    # Retrieval Configuration
    TOP_K: int = 3
    
    # CORS Configuration (comma-separated string, will be split)
    CORS_ORIGINS_STR: str = "http://localhost:3000,http://localhost:5173"
    
    @property
    def CORS_ORIGINS(self) -> list[str]:
        """Parse CORS origins from comma-separated string."""
        return [origin.strip() for origin in self.CORS_ORIGINS_STR.split(",") if origin.strip()]


# Create settings instance
settings = Settings()

# Ensure Chroma DB directory exists
Path(settings.CHROMA_DB_PATH).mkdir(parents=True, exist_ok=True)
