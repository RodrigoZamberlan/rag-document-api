import os
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional


# Find .env file - check project root first, then backend directory
_config_dir = Path(__file__).parent.parent.parent  # Go up to project root
_env_file = _config_dir / ".env"
if not _env_file.exists():
    _env_file = _config_dir / "backend" / ".env"  # Fallback to backend/.env


class Settings(BaseSettings):
    """Application configuration settings."""
    
    model_config = SettingsConfigDict(
        env_file=str(_env_file) if _env_file.exists() else ".env",
        env_file_encoding="utf-8",
        case_sensitive=True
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
