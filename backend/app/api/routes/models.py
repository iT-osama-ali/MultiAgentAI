"""
Model management endpoints.
"""
from fastapi import APIRouter, Depends
from typing import Dict, List

from app.config import Settings, get_settings
from app.dependencies import get_llm_factory
from app.core.llm_factory import LLMFactory

router = APIRouter()


@router.get("/models")
async def list_models(
    llm_factory: LLMFactory = Depends(get_llm_factory),
) -> Dict[str, List[str]]:
    """List available models for each provider."""
    return {
        "openai": llm_factory.get_available_models("openai"),
        "anthropic": llm_factory.get_available_models("anthropic"),
        "gemini": llm_factory.get_available_models("gemini"),
    }


@router.get("/models/providers")
async def list_providers(
    settings: Settings = Depends(get_settings),
) -> Dict[str, Dict]:
    """List available LLM providers and their status."""
    return {
        "openai": {
            "name": "OpenAI",
            "configured": bool(settings.openai_api_key),
            "default_model": "gpt-4-turbo-preview",
        },
        "anthropic": {
            "name": "Anthropic Claude",
            "configured": bool(settings.anthropic_api_key),
            "default_model": "claude-3-sonnet",
        },
        "gemini": {
            "name": "Google Gemini",
            "configured": bool(settings.google_api_key),
            "default_model": "gemini-pro",
        },
    }
