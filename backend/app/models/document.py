"""
Pydantic models for document and RAG operations.
"""
from typing import List, Optional, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field


class DocumentChunk(BaseModel):
    """A chunk of a document."""
    chunk_id: str
    document_id: str
    content: str
    metadata: Dict[str, Any] = Field(default_factory=dict)
    embedding: Optional[List[float]] = None


class Document(BaseModel):
    """Document model."""
    document_id: str
    filename: str
    content: str
    file_type: str
    file_size: int
    chunks: Optional[List[DocumentChunk]] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)
    uploaded_at: datetime = Field(default_factory=datetime.utcnow)


class UploadResponse(BaseModel):
    """Response after document upload."""
    document_id: str
    filename: str
    file_size: int
    chunks_created: int
    message: str


class SearchQuery(BaseModel):
    """Query for semantic search."""
    query: str = Field(..., min_length=1)
    top_k: int = Field(default=5, ge=1, le=20)
    filter_metadata: Optional[Dict[str, Any]] = None


class SearchResult(BaseModel):
    """Single search result."""
    chunk_id: str
    document_id: str
    content: str
    score: float
    metadata: Dict[str, Any]


class SearchResponse(BaseModel):
    """Response from semantic search."""
    query: str
    results: List[SearchResult]
    total_results: int
