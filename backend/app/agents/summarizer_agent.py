"""
Summarizer agent for condensing information.
"""
from typing import Dict, Any

from langchain_core.language_models import BaseChatModel

from app.agents.base import BaseAgent
from app.models.agent import AgentType, AgentStatus
from app.core.prompt_templates import SUMMARIZER_AGENT_SYSTEM
from app.utils.logger import get_logger

logger = get_logger(__name__)


class SummarizerAgent(BaseAgent):
    """Agent specialized in summarization."""
    
    def __init__(
        self,
        llm: BaseChatModel,
        verbose: bool = False,
    ):
        """Initialize summarizer agent."""
        super().__init__(
            agent_type=AgentType.SUMMARIZER,
            llm=llm,
            tools=[],
            verbose=verbose,
        )
    
    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute summarization task.
        
        Args:
            input_data: Must contain 'text' key with content to summarize
            
        Returns:
            Dictionary with summary
        """
        try:
            text = input_data.get("text", "")
            max_length = input_data.get("max_length", 200)
            
            logger.info("Summarizer agent executing", text_length=len(text))
            self.update_state(status=AgentStatus.THINKING)
            
            # Create summarization prompt
            prompt = f"""{SUMMARIZER_AGENT_SYSTEM}

Please summarize the following text in approximately {max_length} words:

{text}

Summary:"""
            
            messages = [("human", prompt)]
            response = await self.llm.ainvoke(messages)
            summary = response.content
            
            self.update_state(
                status=AgentStatus.COMPLETED,
                final_output=summary,
            )
            
            logger.info(
                "Summarizer agent completed",
                original_length=len(text),
                summary_length=len(summary)
            )
            
            return {
                "agent_type": "summarizer",
                "output": summary,
                "original_length": len(text),
                "summary_length": len(summary),
                "success": True,
            }
            
        except Exception as e:
            error_msg = f"Summarizer agent error: {str(e)}"
            logger.error("Summarizer agent failed", error=str(e))
            
            self.update_state(
                status=AgentStatus.FAILED,
                error=error_msg,
            )
            
            return {
                "agent_type": "summarizer",
                "output": None,
                "success": False,
                "error": error_msg,
            }
