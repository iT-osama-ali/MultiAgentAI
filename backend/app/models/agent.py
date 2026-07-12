"""
Pydantic models for agent operations.
"""
from typing import List, Optional, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field
from enum import Enum


class AgentType(str, Enum):
    """Types of agents in the system."""
    RESEARCH = "research"
    TOOL = "tool"
    SUMMARIZER = "summarizer"
    MEMORY = "memory"
    ORCHESTRATOR = "orchestrator"


class AgentStatus(str, Enum):
    """Agent execution status."""
    IDLE = "idle"
    THINKING = "thinking"
    EXECUTING = "executing"
    COMPLETED = "completed"
    FAILED = "failed"


class ToolCall(BaseModel):
    """Tool call information."""
    tool_name: str
    tool_input: Dict[str, Any]
    tool_output: Optional[Any] = None
    execution_time: Optional[float] = None
    success: bool = True
    error: Optional[str] = None


class AgentState(BaseModel):
    """Current state of an agent."""
    agent_type: AgentType
    status: AgentStatus
    current_step: int = 0
    max_steps: int = 10
    messages: List[str] = Field(default_factory=list)
    tool_calls: List[ToolCall] = Field(default_factory=list)
    intermediate_results: Dict[str, Any] = Field(default_factory=dict)
    final_output: Optional[str] = None
    error: Optional[str] = None


class AgentDebugInfo(BaseModel):
    """Debug information for agent execution."""
    session_id: str
    agent_states: List[AgentState]
    execution_graph: Optional[Dict[str, Any]] = None
    total_execution_time: float
    tokens_used: int
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class AgentConfig(BaseModel):
    """Configuration for agent behavior."""
    agent_type: AgentType
    llm_provider: str = "openai"
    model: str = "gpt-4-turbo-preview"
    temperature: float = 0.7
    max_iterations: int = 10
    enable_tools: bool = True
    enable_memory: bool = True
    verbose: bool = False
