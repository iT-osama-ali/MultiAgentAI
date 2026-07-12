"""
Health check endpoints.
"""
from fastapi import APIRouter, Depends
from datetime import datetime

from app.config import Settings, get_settings
from app.dependencies import get_vector_service
from app.services.vector_service import VectorService

router = APIRouter()


@router.get("/health")
async def health_check():
    """Basic health check."""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
    }


@router.get("/health/detailed")
async def detailed_health_check(
    settings: Settings = Depends(get_settings),
    vector_service: VectorService = Depends(get_vector_service),
):
    """Detailed health check with service status."""
    
    # Check vector database
    try:
        stats = await vector_service.get_collection_stats()
        vector_status = "healthy"
    except Exception as e:
        stats = {"error": str(e)}
        vector_status = "unhealthy"
    
    # Check LLM API keys
    llm_status = {
        "openai": "configured" if settings.openai_api_key else "not_configured",
        "anthropic": "configured" if settings.anthropic_api_key else "not_configured",
        "gemini": "configured" if settings.google_api_key else "not_configured",
    }
    
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "version": settings.app_version,
        "environment": settings.environment,
        "services": {
            "vector_db": {
                "status": vector_status,
                "stats": stats,
            },
            "llm_providers": llm_status,
        }
    }
