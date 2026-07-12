"""
Dependency injection for FastAPI.
"""
from functools import lru_cache

from app.config import Settings, get_settings
from app.core.llm_factory import LLMFactory
from app.services.embedding_service import EmbeddingService
from app.services.vector_service import VectorService
from app.services.rag_service import RAGService
from app.services.memory_service import MemoryService


@lru_cache()
def get_llm_factory() -> LLMFactory:
    """Get LLM factory instance."""
    settings = get_settings()
    return LLMFactory(settings)


@lru_cache()
def get_embedding_service() -> EmbeddingService:
    """Get embedding service instance."""
    settings = get_settings()
    return EmbeddingService(settings)


@lru_cache()
def get_vector_service() -> VectorService:
    """Get vector service instance."""
    settings = get_settings()
    return VectorService(settings)


@lru_cache()
def get_memory_service() -> MemoryService:
    """Get memory service instance."""
    settings = get_settings()
    return MemoryService(settings)


@lru_cache()
def get_rag_service() -> RAGService:
    """Get RAG service instance."""
    settings = get_settings()
    embedding_service = get_embedding_service()
    vector_service = get_vector_service()
    return RAGService(settings, embedding_service, vector_service)
