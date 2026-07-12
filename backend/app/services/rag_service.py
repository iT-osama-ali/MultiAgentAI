"""
RAG (Retrieval Augmented Generation) service.
Handles document processing, storage, and retrieval.
"""
from typing import List, Optional
import uuid
from pathlib import Path
import aiofiles

from app.config import Settings
from app.models.document import Document, DocumentChunk, SearchResult, UploadResponse
from app.services.embedding_service import EmbeddingService
from app.services.vector_service import VectorService
from app.utils.text_processing import TextProcessor
from app.core.exceptions import DocumentProcessingError
from app.utils.logger import get_logger

logger = get_logger(__name__)


class RAGService:
    """Service for RAG operations."""
    
    def __init__(
        self,
        settings: Settings,
        embedding_service: EmbeddingService,
        vector_service: VectorService,
    ):
        """Initialize RAG service."""
        self.settings = settings
        self.embedding_service = embedding_service
        self.vector_service = vector_service
        self.text_processor = TextProcessor()
        
        # Ensure upload directory exists
        Path(settings.upload_dir).mkdir(parents=True, exist_ok=True)
    
    async def process_document(
        self,
        filename: str,
        content: str,
        file_type: str,
        file_size: int,
    ) -> UploadResponse:
        """
        Process and store a document.
        
        Args:
            filename: Name of the file
            content: Document content
            file_type: File extension
            file_size: Size in bytes
            
        Returns:
            UploadResponse with processing details
        """
        try:
            document_id = str(uuid.uuid4())
            
            logger.info(
                "Processing document",
                document_id=document_id,
                filename=filename,
                size=file_size
            )
            
            # Clean text
            cleaned_content = self.text_processor.clean_text(content)
            
            # Extract keywords for metadata
            keywords = self.text_processor.extract_keywords(cleaned_content)
            
            # Chunk the document
            text_chunks = self.text_processor.chunk_text(cleaned_content)
            
            # Create document chunks with embeddings
            chunks: List[DocumentChunk] = []
            
            # Generate embeddings for all chunks
            embeddings = await self.embedding_service.embed_texts(text_chunks)
            
            for i, (chunk_text, embedding) in enumerate(zip(text_chunks, embeddings)):
                chunk = DocumentChunk(
                    chunk_id=f"{document_id}_chunk_{i}",
                    document_id=document_id,
                    content=chunk_text,
                    embedding=embedding,
                    metadata={
                        "filename": filename,
                        "file_type": file_type,
                        "chunk_index": i,
                        "keywords": keywords[:5],  # Top 5 keywords
                    }
                )
                chunks.append(chunk)
            
            # Store in vector database
            await self.vector_service.add_chunks(chunks)
            
            logger.info(
                "Document processed successfully",
                document_id=document_id,
                chunks_created=len(chunks)
            )
            
            return UploadResponse(
                document_id=document_id,
                filename=filename,
                file_size=file_size,
                chunks_created=len(chunks),
                message="Document processed and stored successfully"
            )
            
        except Exception as e:
            logger.error("Document processing failed", error=str(e))
            raise DocumentProcessingError(f"Failed to process document: {e}")
    
    async def search_documents(
        self,
        query: str,
        top_k: int = 5,
        filter_metadata: Optional[dict] = None
    ) -> List[SearchResult]:
        """
        Search for relevant document chunks.
        
        Args:
            query: Search query
            top_k: Number of results to return
            filter_metadata: Optional metadata filters
            
        Returns:
            List of search results
        """
        try:
            # Generate query embedding
            query_embedding = await self.embedding_service.embed_text(query)
            
            # Search vector store
            results = await self.vector_service.search(
                query_embedding=query_embedding,
                top_k=top_k,
                filter_metadata=filter_metadata
            )
            
            logger.info("Document search completed", query=query, results=len(results))
            return results
            
        except Exception as e:
            logger.error("Document search failed", error=str(e))
            raise
    
    async def get_context_for_query(
        self,
        query: str,
        top_k: int = 3
    ) -> str:
        """
        Get formatted context for a query.
        
        Args:
            query: User query
            top_k: Number of chunks to retrieve
            
        Returns:
            Formatted context string
        """
        results = await self.search_documents(query, top_k=top_k)
        
        if not results:
            return "No relevant context found."
        
        context_parts = []
        for i, result in enumerate(results, 1):
            context_parts.append(
                f"[Source {i} - {result.metadata.get('filename', 'Unknown')}]\n"
                f"{result.content}\n"
            )
        
        return "\n".join(context_parts)
    
    async def delete_document(self, document_id: str) -> None:
        """Delete a document and all its chunks."""
        await self.vector_service.delete_document(document_id)
        logger.info("Document deleted", document_id=document_id)
