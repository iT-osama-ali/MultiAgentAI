"""
Chat endpoints for conversational AI.
"""
import uuid
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from langchain.tools import StructuredTool

from app.config import Settings, get_settings
from app.models.chat import ChatRequest, ChatResponse, MessageRole
from app.dependencies import (
    get_llm_factory,
    get_memory_service,
    get_rag_service,
)
from app.core.llm_factory import LLMFactory
from app.services.memory_service import MemoryService
from app.services.rag_service import RAGService
from app.agents.orchestrator import MultiAgentOrchestrator
from app.tools.calculator import CalculatorTool
from app.tools.web_search import WebSearchTool
from app.tools.document_retriever import DocumentRetrieverTool
from app.utils.logger import get_logger

router = APIRouter()
logger = get_logger(__name__)


@router.post("/chat", response_model=ChatResponse)
async def chat(
    chat_request: ChatRequest,
    settings: Settings = Depends(get_settings),
    llm_factory: LLMFactory = Depends(get_llm_factory),
    memory_service: MemoryService = Depends(get_memory_service),
    rag_service: RAGService = Depends(get_rag_service),
):
    """
    Main chat endpoint with multi-agent orchestration.
    
    Supports:
    - Multi-agent workflows
    - Tool calling
    - RAG (if use_rag=True)
    - Memory management
    - Multiple LLM providers
    """
    try:
        # Generate session ID if not provided
        session_id = chat_request.session_id or str(uuid.uuid4())
        
        logger.info(
            "Chat request received",
            session_id=session_id,
            message_length=len(chat_request.message),
            provider=chat_request.llm_provider or settings.default_llm_provider,
        )
        
        # Add user message to memory
        memory_service.add_message(
            session_id=session_id,
            role=MessageRole.USER,
            content=chat_request.message,
        )
        
        # Create LLM instance
        llm = llm_factory.create_llm(
            provider=chat_request.llm_provider or settings.default_llm_provider,
            model=chat_request.model or settings.default_model,
            temperature=chat_request.temperature or settings.default_temperature,
        )
        
        # Initialize tools
        tools = []
        
        if chat_request.use_tools:
            # Add calculator tool
            calc_tool = CalculatorTool()
            tools.append(
                StructuredTool.from_function(
                    func=calc_tool.execute,
                    name=calc_tool.name,
                    description=calc_tool.description,
                    coroutine=calc_tool.execute,
                )
            )
            
            # Add web search tool
            search_tool = WebSearchTool()
            tools.append(
                StructuredTool.from_function(
                    func=search_tool.execute,
                    name=search_tool.name,
                    description=search_tool.description,
                    coroutine=search_tool.execute,
                )
            )
            
            # Add document retriever if RAG is enabled
            if chat_request.use_rag:
                doc_tool = DocumentRetrieverTool(rag_service)
                tools.append(
                    StructuredTool.from_function(
                        func=doc_tool.execute,
                        name=doc_tool.name,
                        description=doc_tool.description,
                        coroutine=doc_tool.execute,
                    )
                )
        
        # Get chat history
        chat_history = memory_service.get_recent_messages(
            session_id=session_id,
            limit=settings.memory_window_size
        )
        
        # Create orchestrator and execute
        orchestrator = MultiAgentOrchestrator(
            llm=llm,
            tools=tools,
            verbose=chat_request.enable_debug,
        )
        
        result = await orchestrator.execute({
            "query": chat_request.message,
            "chat_history": chat_history,
            "use_tools": chat_request.use_tools,
            "use_rag": chat_request.use_rag,
        })
        
        response_message = result["output"]
        
        # Add assistant message to memory
        memory_service.add_message(
            session_id=session_id,
            role=MessageRole.ASSISTANT,
            content=response_message,
        )
        
        # Prepare response
        response = ChatResponse(
            message=response_message,
            session_id=session_id,
            model_used=chat_request.model or settings.default_model,
            provider=chat_request.llm_provider or settings.default_llm_provider,
            reasoning_steps=result.get("reasoning_steps") if chat_request.enable_debug else None,
        )
        
        logger.info(
            "Chat response generated",
            session_id=session_id,
            response_length=len(response_message),
            agents_used=len(result.get("agents_used", [])),
        )
        
        return response
        
    except Exception as e:
        logger.error("Chat request failed", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/chat/history/{session_id}")
async def get_chat_history(
    session_id: str,
    memory_service: MemoryService = Depends(get_memory_service),
):
    """Get chat history for a session."""
    try:
        history = memory_service.get_chat_history(session_id)
        summary = memory_service.get_session_summary(session_id)
        
        return {
            "session_id": session_id,
            "messages": [msg.dict() for msg in history],
            "summary": summary,
        }
    except Exception as e:
        logger.error("Failed to get chat history", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/chat/history/{session_id}")
async def clear_chat_history(
    session_id: str,
    memory_service: MemoryService = Depends(get_memory_service),
):
    """Clear chat history for a session."""
    try:
        memory_service.clear_session(session_id)
        return {"message": "Chat history cleared", "session_id": session_id}
    except Exception as e:
        logger.error("Failed to clear chat history", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))
