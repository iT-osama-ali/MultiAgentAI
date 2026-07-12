"""
Service for generating embeddings.
"""
from typing import List
from langchain_openai import OpenAIEmbeddings
from langchain_core.embeddings import Embeddings

from app.config import Settings
from app.utils.logger import get_logger

logger = get_logger(__name__)


class EmbeddingService:
    """Service for generating text embeddings."""
    
    def __init__(self, settings: Settings):
        """Initialize embedding service."""
        self.settings = settings
        self._embeddings: Embeddings = None
    
    @property
    def embeddings(self) -> Embeddings:
        """Lazy load embeddings model."""
        if self._embeddings is None:
            logger.info("Initializing embeddings model", model=self.settings.embedding_model)
            self._embeddings = OpenAIEmbeddings(
                model=self.settings.embedding_model,
                openai_api_key=self.settings.openai_api_key,
            )
        return self._embeddings
    
    async def embed_text(self, text: str) -> List[float]:
        """
        Generate embedding for a single text.
        
        Args:
            text: Text to embed
            
        Returns:
            List of floats representing the embedding
        """
        try:
            embedding = await self.embeddings.aembed_query(text)
            logger.debug("Generated embedding", text_length=len(text))
            return embedding
        except Exception as e:
            logger.error("Failed to generate embedding", error=str(e))
            raise
    
    async def embed_texts(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings for multiple texts.
        
        Args:
            texts: List of texts to embed
            
        Returns:
            List of embeddings
        """
        try:
            embeddings = await self.embeddings.aembed_documents(texts)
            logger.debug("Generated embeddings", count=len(texts))
            return embeddings
        except Exception as e:
            logger.error("Failed to generate embeddings", error=str(e))
            raise
