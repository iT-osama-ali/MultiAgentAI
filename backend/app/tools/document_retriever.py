"""
Document retriever tool for RAG.
"""
from typing import Optional

from app.tools.base import BaseTool, ToolOutput
from app.services.rag_service import RAGService
from app.utils.logger import get_logger

logger = get_logger(__name__)


class DocumentRetrieverTool(BaseTool):
    """Tool for retrieving relevant documents."""
    
    name = "document_retriever"
    description = """Useful for retrieving relevant information from uploaded documents.
    Input should be a search query or question.
    Returns relevant document excerpts that can help answer the question."""
    
    def __init__(self, rag_service: RAGService):
        """Initialize with RAG service."""
        self.rag_service = rag_service
    
    async def execute(self, query: str, top_k: int = 3) -> ToolOutput:
        """
        Retrieve relevant documents.
        
        Args:
            query: Search query
            top_k: Number of results to return
            
        Returns:
            ToolOutput with retrieved documents
        """
        try:
            logger.info("Retrieving documents", query=query, top_k=top_k)
            
            # Search for relevant chunks
            results = await self.rag_service.search_documents(
                query=query,
                top_k=top_k
            )
            
            if not results:
                return ToolOutput(
                    success=True,
                    result={
                        "message": "No relevant documents found.",
                        "results": []
                    }
                )
            
            # Format results
            formatted_results = []
            for i, result in enumerate(results, 1):
                formatted_results.append({
                    "position": i,
                    "content": result.content,
                    "source": result.metadata.get("filename", "Unknown"),
                    "relevance_score": round(result.score, 3),
                })
            
            logger.info(
                "Documents retrieved",
                query=query,
                results_count=len(formatted_results)
            )
            
            return ToolOutput(
                success=True,
                result={
                    "query": query,
                    "results": formatted_results,
                    "total_found": len(formatted_results),
                }
            )
            
        except Exception as e:
            error_msg = f"Document retrieval error: {str(e)}"
            logger.error("Document retrieval failed", query=query, error=str(e))
            
            return ToolOutput(
                success=False,
                result=None,
                error=error_msg
            )
