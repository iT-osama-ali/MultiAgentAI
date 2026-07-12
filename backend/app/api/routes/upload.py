"""
File upload endpoints for RAG.
"""
from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from pathlib import Path
import aiofiles

from app.config import Settings, get_settings
from app.dependencies import get_rag_service
from app.services.rag_service import RAGService
from app.models.document import UploadResponse, SearchQuery, SearchResponse
from app.utils.logger import get_logger

router = APIRouter()
logger = get_logger(__name__)


@router.post("/upload", response_model=UploadResponse)
async def upload_document(
    file: UploadFile = File(...),
    settings: Settings = Depends(get_settings),
    rag_service: RAGService = Depends(get_rag_service),
):
    """
    Upload a document for RAG.
    
    Supported formats: PDF, TXT, DOCX, MD
    """
    try:
        # Validate file extension
        file_ext = Path(file.filename).suffix.lower()
        if file_ext not in settings.allowed_extensions_list:
            raise HTTPException(
                status_code=400,
                detail=f"File type {file_ext} not allowed. Allowed: {settings.allowed_extensions}"
            )
        
        # Read file content
        content = await file.read()
        file_size = len(content)
        
        # Validate file size
        if file_size > settings.max_upload_size:
            raise HTTPException(
                status_code=400,
                detail=f"File too large. Max size: {settings.max_upload_size} bytes"
            )
        
        logger.info(
            "Processing upload",
            filename=file.filename,
            size=file_size,
            type=file_ext
        )
        
        # Extract text based on file type
        if file_ext == ".txt" or file_ext == ".md":
            text_content = content.decode("utf-8")
        elif file_ext == ".pdf":
            # Simple PDF text extraction
            try:
                from pypdf import PdfReader
                from io import BytesIO
                
                pdf_file = BytesIO(content)
                reader = PdfReader(pdf_file)
                text_content = ""
                for page in reader.pages:
                    text_content += page.extract_text() + "\n"
            except Exception as e:
                raise HTTPException(status_code=400, detail=f"Failed to parse PDF: {e}")
        elif file_ext == ".docx":
            # Simple DOCX text extraction
            try:
                from docx import Document
                from io import BytesIO
                
                docx_file = BytesIO(content)
                doc = Document(docx_file)
                text_content = "\n".join([para.text for para in doc.paragraphs])
            except Exception as e:
                raise HTTPException(status_code=400, detail=f"Failed to parse DOCX: {e}")
        else:
            raise HTTPException(status_code=400, detail=f"Unsupported file type: {file_ext}")
        
        # Process document through RAG pipeline
        result = await rag_service.process_document(
            filename=file.filename,
            content=text_content,
            file_type=file_ext,
            file_size=file_size,
        )
        
        logger.info(
            "Document uploaded successfully",
            document_id=result.document_id,
            chunks=result.chunks_created
        )
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Upload failed", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/search", response_model=SearchResponse)
async def search_documents(
    query: SearchQuery,
    rag_service: RAGService = Depends(get_rag_service),
):
    """Search uploaded documents."""
    try:
        results = await rag_service.search_documents(
            query=query.query,
            top_k=query.top_k,
            filter_metadata=query.filter_metadata,
        )
        
        return SearchResponse(
            query=query.query,
            results=results,
            total_results=len(results),
        )
        
    except Exception as e:
        logger.error("Search failed", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/documents/{document_id}")
async def delete_document(
    document_id: str,
    rag_service: RAGService = Depends(get_rag_service),
):
    """Delete a document and its chunks."""
    try:
        await rag_service.delete_document(document_id)
        return {"message": "Document deleted", "document_id": document_id}
    except Exception as e:
        logger.error("Delete failed", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))
