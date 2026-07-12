"""
Pydantic models for chat-related operations.
"""
from typing import List, Optional, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field
from enum import Enum


class MessageRole(str, Enum):
    """Message role types."""
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"
    TOOL = "tool"


class LLMProvider(str, Enum):
    """Supported LLM providers."""
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    GEMINI = "gemini"


class ChatMessage(BaseModel):
    """Single chat message."""
    role: MessageRole
    content: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    metadata: Optional[Dict[str, Any]] = None


class ChatRequest(BaseModel):
    """Request for chat endpoint."""
    message: str = Field(..., min_length=1, max_length=10000)
    session_id: Optional[str] = None
    llm_provider: Optional[LLMProvider] = None
    model: Optional[str] = None
    temperature: Optional[float] = Field(None, ge=0.0, le=2.0)
    enable_debug: bool = False
    use_tools: bool = True
    use_rag: bool = False


class AgentStep(BaseModel):
    """Single step in agent reasoning."""
    step_number: int
    agent_name: str
    action: str
    observation: Optional[str] = None
    thought: Optional[str] = None
    tool_used: Optional[str] = None
    tool_input: Optional[Dict[str, Any]] = None
    tool_output: Optional[Any] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class ChatResponse(BaseModel):
    """Response from chat endpoint."""
    message: str
    session_id: str
    model_used: str
    provider: str
    tokens_used: Optional[int] = None
    reasoning_steps: Optional[List[AgentStep]] = None
    sources: Optional[List[str]] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    
    model_config = {"protected_namespaces": ()}


class ChatHistory(BaseModel):
    """Chat session history."""
    session_id: str
    messages: List[ChatMessage]
    created_at: datetime
    updated_at: datetime
