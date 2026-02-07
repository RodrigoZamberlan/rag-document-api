from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class UploadResponse(BaseModel):
    """Response model for document upload."""
    message: str
    document_id: str
    filename: str
    chunks_created: int


class QuestionRequest(BaseModel):
    """Request model for asking questions."""
    question: str
    top_k: Optional[int] = None


class QuestionResponse(BaseModel):
    """Response model for question answering."""
    answer: str
    sources: List[str]
    question: str


class DocumentInfo(BaseModel):
    """Model for document information."""
    document_id: str
    filename: str
    upload_date: datetime
    chunk_count: int


class DocumentsListResponse(BaseModel):
    """Response model for listing documents."""
    documents: List[DocumentInfo]
    total: int


class HealthResponse(BaseModel):
    """Response model for health check."""
    status: str
    message: str
