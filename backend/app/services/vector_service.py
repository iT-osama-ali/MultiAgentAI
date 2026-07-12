"""
Service for vector database operations using ChromaDB.
"""
from typing import List, Dict, Any, Optional
import uuid
import chromadb
from chromadb.config import Settings as ChromaSettings

from app.config import Settings
from app.models.document import DocumentChunk, SearchResult
from app.core.exceptions import VectorStoreError
from app.utils.logger import get_logger

logger = get_logger(__name__)


class VectorService:
    """Service for vector database operations."""
    
    def __init__(self, settings: Settings):
        """Initialize vector service."""
        self.settings = settings
        self._client: Optional[chromadb.Client] = None
        self._collection = None
    
    @property
    def client(self) -> chromadb.Client:
        """Lazy load ChromaDB client."""
        if self._client is None:
            logger.info("Initializing ChromaDB client")
            self._client = chromadb.Client(
                ChromaSettings(
                    persist_directory=self.settings.chroma_persist_directory,
                    anonymized_telemetry=False,
                )
            )
        return self._client
    
    @property
    def collection(self):
        """Get or create collection."""
        if self._collection is None:
            try:
                self._collection = self.client.get_or_create_collection(
                    name=self.settings.chroma_collection_name,
                    metadata={"description": "Document embeddings for RAG"}
                )
                logger.info("Collection ready", name=self.settings.chroma_collection_name)
            except Exception as e:
                logger.error("Failed to get collection", error=str(e))
                raise VectorStoreError(f"Failed to initialize collection: {e}")
        return self._collection
    
    async def add_chunks(self, chunks: List[DocumentChunk]) -> None:
        """
        Add document chunks to vector store.
        
        Args:
            chunks: List of document chunks with embeddings
        """
        try:
            ids = [chunk.chunk_id for chunk in chunks]
            embeddings = [chunk.embedding for chunk in chunks]
            documents = [chunk.content for chunk in chunks]
            metadatas = [
                {
                    "document_id": chunk.document_id,
                    **chunk.metadata
                }
                for chunk in chunks
            ]
            
            self.collection.add(
                ids=ids,
                embeddings=embeddings,
                documents=documents,
                metadatas=metadatas,
            )
            
            logger.info("Added chunks to vector store", count=len(chunks))
            
        except Exception as e:
            logger.error("Failed to add chunks", error=str(e))
            raise VectorStoreError(f"Failed to add chunks: {e}")
    
    async def search(
        self,
        query_embedding: List[float],
        top_k: int = 5,
        filter_metadata: Optional[Dict[str, Any]] = None
    ) -> List[SearchResult]:
        """
        Search for similar chunks.
        
        Args:
            query_embedding: Query embedding vector
            top_k: Number of results to return
            filter_metadata: Optional metadata filters
            
        Returns:
            List of search results
        """
        try:
            where = filter_metadata if filter_metadata else None
            
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=top_k,
                where=where,
            )
            
            search_results = []
            if results["ids"] and results["ids"][0]:
                for i, chunk_id in enumerate(results["ids"][0]):
                    search_results.append(
                        SearchResult(
                            chunk_id=chunk_id,
                            document_id=results["metadatas"][0][i].get("document_id", ""),
                            content=results["documents"][0][i],
                            score=1 - results["distances"][0][i],  # Convert distance to similarity
                            metadata=results["metadatas"][0][i],
                        )
                    )
            
            logger.info("Search completed", results_count=len(search_results))
            return search_results
            
        except Exception as e:
            logger.error("Search failed", error=str(e))
            raise VectorStoreError(f"Search failed: {e}")
    
    async def delete_document(self, document_id: str) -> None:
        """
        Delete all chunks for a document.
        
        Args:
            document_id: Document ID to delete
        """
        try:
            self.collection.delete(
                where={"document_id": document_id}
            )
            logger.info("Deleted document chunks", document_id=document_id)
        except Exception as e:
            logger.error("Failed to delete document", error=str(e))
            raise VectorStoreError(f"Failed to delete document: {e}")
    
    async def get_collection_stats(self) -> Dict[str, Any]:
        """Get statistics about the collection."""
        try:
            count = self.collection.count()
            return {
                "total_chunks": count,
                "collection_name": self.settings.chroma_collection_name,
            }
        except Exception as e:
            logger.error("Failed to get stats", error=str(e))
            return {"error": str(e)}
