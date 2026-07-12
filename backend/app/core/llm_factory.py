"""
Factory for creating LLM instances based on provider.
Supports OpenAI, Anthropic Claude, and Google Gemini.
"""
from typing import Optional
from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.language_models import BaseChatModel

from app.config import Settings
from app.core.exceptions import LLMProviderError, InvalidModelError
from app.utils.logger import get_logger

logger = get_logger(__name__)


class LLMFactory:
    """Factory for creating LLM instances."""
    
    # Model mappings for each provider
    OPENAI_MODELS = {
        "gpt-4-turbo-preview": "gpt-4-turbo-preview",
        "gpt-4": "gpt-4",
        "gpt-3.5-turbo": "gpt-3.5-turbo",
    }
    
    ANTHROPIC_MODELS = {
        "claude-3-opus": "claude-3-opus-20240229",
        "claude-3-sonnet": "claude-3-sonnet-20240229",
        "claude-3-haiku": "claude-3-haiku-20240307",
    }
    
    GEMINI_MODELS = {
        "gemini-pro": "gemini-pro",
        "gemini-1.5-pro": "gemini-1.5-pro-latest",
    }
    
    def __init__(self, settings: Settings):
        """Initialize factory with settings."""
        self.settings = settings
    
    def create_llm(
        self,
        provider: Optional[str] = None,
        model: Optional[str] = None,
        temperature: Optional[float] = None,
        **kwargs
    ) -> BaseChatModel:
        """
        Create an LLM instance based on provider.
        
        Args:
            provider: LLM provider (openai, anthropic, gemini)
            model: Model name
            temperature: Temperature for generation
            **kwargs: Additional provider-specific arguments
            
        Returns:
            BaseChatModel instance
            
        Raises:
            LLMProviderError: If provider is not supported or API key missing
            InvalidModelError: If model is not valid for provider
        """
        provider = (provider or self.settings.default_llm_provider).lower()
        model = model or self.settings.default_model
        temperature = temperature if temperature is not None else self.settings.default_temperature
        
        logger.info(
            "Creating LLM instance",
            provider=provider,
            model=model,
            temperature=temperature
        )
        
        try:
            if provider in ["openai", "gpt"]:
                return self._create_openai(model, temperature, **kwargs)
            elif provider in ["anthropic", "claude"]:
                return self._create_anthropic(model, temperature, **kwargs)
            elif provider in ["gemini", "google"]:
                return self._create_gemini(model, temperature, **kwargs)
            else:
                raise LLMProviderError(f"Unsupported provider: {provider}")
                
        except Exception as e:
            logger.error("Failed to create LLM", provider=provider, error=str(e))
            raise
    
    def _create_openai(
        self,
        model: str,
        temperature: float,
        **kwargs
    ) -> ChatOpenAI:
        """Create OpenAI LLM instance."""
        api_key = self.settings.openai_api_key
        if not api_key:
            raise LLMProviderError("OpenAI API key not configured")
        
        # Validate model
        if model not in self.OPENAI_MODELS and not model.startswith("gpt-"):
            raise InvalidModelError(f"Invalid OpenAI model: {model}")
        
        return ChatOpenAI(
            model=model,
            temperature=temperature,
            openai_api_key=api_key,
            max_tokens=kwargs.get("max_tokens", self.settings.max_tokens),
            **kwargs
        )
    
    def _create_anthropic(
        self,
        model: str,
        temperature: float,
        **kwargs
    ) -> ChatAnthropic:
        """Create Anthropic Claude LLM instance."""
        api_key = self.settings.anthropic_api_key
        if not api_key:
            raise LLMProviderError("Anthropic API key not configured")
        
        # Map short names to full model names
        if model in self.ANTHROPIC_MODELS:
            model = self.ANTHROPIC_MODELS[model]
        elif not model.startswith("claude-"):
            raise InvalidModelError(f"Invalid Anthropic model: {model}")
        
        return ChatAnthropic(
            model=model,
            temperature=temperature,
            anthropic_api_key=api_key,
            max_tokens=kwargs.get("max_tokens", self.settings.max_tokens),
            **kwargs
        )
    
    def _create_gemini(
        self,
        model: str,
        temperature: float,
        **kwargs
    ) -> ChatGoogleGenerativeAI:
        """Create Google Gemini LLM instance."""
        api_key = self.settings.google_api_key
        if not api_key:
            raise LLMProviderError("Google API key not configured")
        
        # Map short names to full model names
        if model in self.GEMINI_MODELS:
            model = self.GEMINI_MODELS[model]
        elif not model.startswith("gemini-"):
            raise InvalidModelError(f"Invalid Gemini model: {model}")
        
        return ChatGoogleGenerativeAI(
            model=model,
            temperature=temperature,
            google_api_key=api_key,
            max_output_tokens=kwargs.get("max_tokens", self.settings.max_tokens),
            **kwargs
        )
    
    def get_available_models(self, provider: str) -> list[str]:
        """Get list of available models for a provider."""
        provider = provider.lower()
        if provider in ["openai", "gpt"]:
            return list(self.OPENAI_MODELS.keys())
        elif provider in ["anthropic", "claude"]:
            return list(self.ANTHROPIC_MODELS.keys())
        elif provider in ["gemini", "google"]:
            return list(self.GEMINI_MODELS.keys())
        else:
            return []
