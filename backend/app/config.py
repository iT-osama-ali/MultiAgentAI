"""
Configuration management using Pydantic Settings.
Loads from environment variables and .env file.
"""
from typing import List, Optional
from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings with validation."""
    
    # Application
    app_name: str = "MultiAgentAI"
    app_version: str = "1.0.0"
    environment: str = "development"
    debug: bool = True
    log_level: str = "INFO"
    
    # API Configuration
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    cors_origins: str = "http://localhost:3000"
    
    @property
    def cors_origins_list(self) -> List[str]:
        """Parse CORS origins from comma-separated string."""
        return [origin.strip() for origin in self.cors_origins.split(",")]
    
    # LLM API Keys
    openai_api_key: Optional[str] = None
    anthropic_api_key: Optional[str] = None
    google_api_key: Optional[str] = None
    
    # Default LLM Settings
    default_llm_provider: str = "openai"
    default_model: str = "gpt-4-turbo-preview"
    default_temperature: float = 0.7
    max_tokens: int = 2000
    
    # Vector Database
    chroma_persist_directory: str = "./data/chroma"
    chroma_collection_name: str = "documents"
    
    # Embedding Model
    embedding_model: str = "text-embedding-3-small"
    embedding_dimension: int = 1536
    
    # Redis
    redis_host: str = "localhost"
    redis_port: int = 6379
    redis_db: int = 0
    redis_password: Optional[str] = None
    
    # File Upload
    max_upload_size: int = 10485760  # 10MB
    upload_dir: str = "./data/uploads"
    allowed_extensions: str = ".pdf,.txt,.docx,.md"
    
    @property
    def allowed_extensions_list(self) -> List[str]:
        """Parse allowed extensions from comma-separated string."""
        return [ext.strip() for ext in self.allowed_extensions.split(",")]
    
    # Rate Limiting
    rate_limit_per_minute: int = 60
    
    # LangSmith
    langchain_tracing_v2: bool = False
    langchain_endpoint: str = "https://api.smith.langchain.com"
    langchain_api_key: Optional[str] = None
    langchain_project: str = "multiagentai"
    
    # Agent Configuration
    max_agent_iterations: int = 10
    agent_timeout_seconds: int = 120
    
    # Memory Configuration
    memory_window_size: int = 10
    enable_long_term_memory: bool = True
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )
    
    def get_llm_api_key(self, provider: str) -> Optional[str]:
        """Get API key for specific LLM provider."""
        key_map = {
            "openai": self.openai_api_key,
            "anthropic": self.anthropic_api_key,
            "claude": self.anthropic_api_key,
            "gemini": self.google_api_key,
            "google": self.google_api_key,
        }
        return key_map.get(provider.lower())
    
    @property
    def is_production(self) -> bool:
        """Check if running in production."""
        return self.environment.lower() == "production"


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
