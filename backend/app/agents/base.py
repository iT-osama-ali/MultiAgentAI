"""
Base agent class and utilities.
"""
from typing import Dict, Any, List, Optional
from abc import ABC, abstractmethod

from langchain_core.language_models import BaseChatModel
from langchain.agents import AgentExecutor, create_openai_functions_agent
from langchain_core.prompts import ChatPromptTemplate

from app.models.agent import AgentType, AgentState, AgentStatus
from app.utils.logger import get_logger

logger = get_logger(__name__)


class BaseAgent(ABC):
    """Base class for all agents."""
    
    def __init__(
        self,
        agent_type: AgentType,
        llm: BaseChatModel,
        tools: Optional[List] = None,
        verbose: bool = False,
    ):
        """
        Initialize base agent.
        
        Args:
            agent_type: Type of agent
            llm: Language model instance
            tools: List of tools available to agent
            verbose: Enable verbose logging
        """
        self.agent_type = agent_type
        self.llm = llm
        self.tools = tools or []
        self.verbose = verbose
        self.state = AgentState(
            agent_type=agent_type,
            status=AgentStatus.IDLE,
        )
    
    @abstractmethod
    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the agent's task.
        
        Args:
            input_data: Input data for the agent
            
        Returns:
            Dictionary with execution results
        """
        pass
    
    def update_state(
        self,
        status: Optional[AgentStatus] = None,
        message: Optional[str] = None,
        **kwargs
    ) -> None:
        """Update agent state."""
        if status:
            self.state.status = status
        if message:
            self.state.messages.append(message)
        
        for key, value in kwargs.items():
            if hasattr(self.state, key):
                setattr(self.state, key, value)
    
    def get_state(self) -> AgentState:
        """Get current agent state."""
        return self.state
    
    def reset_state(self) -> None:
        """Reset agent state."""
        self.state = AgentState(
            agent_type=self.agent_type,
            status=AgentStatus.IDLE,
        )
