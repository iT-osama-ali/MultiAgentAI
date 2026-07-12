"""
Base tool interface and utilities.
"""
from typing import Any, Optional
from abc import ABC, abstractmethod
from pydantic import BaseModel, Field


class ToolInput(BaseModel):
    """Base model for tool inputs."""
    pass


class ToolOutput(BaseModel):
    """Base model for tool outputs."""
    success: bool = True
    result: Any = None
    error: Optional[str] = None


class BaseTool(ABC):
    """Base class for all tools."""
    
    name: str
    description: str
    
    @abstractmethod
    async def execute(self, **kwargs) -> ToolOutput:
        """Execute the tool with given inputs."""
        pass
    
    def to_langchain_tool(self):
        """Convert to LangChain tool format."""
        from langchain.tools import StructuredTool
        
        return StructuredTool.from_function(
            func=self.execute,
            name=self.name,
            description=self.description,
        )
