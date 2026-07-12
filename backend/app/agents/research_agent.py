"""
Research agent for information gathering and analysis.
"""
from typing import Dict, Any, List

from langchain.agents import AgentExecutor, create_openai_functions_agent
from langchain_core.language_models import BaseChatModel

from app.agents.base import BaseAgent
from app.models.agent import AgentType, AgentStatus
from app.core.prompt_templates import RESEARCH_AGENT_SYSTEM, CHAT_TEMPLATE
from app.utils.logger import get_logger

logger = get_logger(__name__)


class ResearchAgent(BaseAgent):
    """Agent specialized in research and information gathering."""
    
    def __init__(
        self,
        llm: BaseChatModel,
        tools: List,
        verbose: bool = False,
    ):
        """Initialize research agent."""
        super().__init__(
            agent_type=AgentType.RESEARCH,
            llm=llm,
            tools=tools,
            verbose=verbose,
        )
        
        # Create agent executor
        prompt = CHAT_TEMPLATE.partial(system_prompt=RESEARCH_AGENT_SYSTEM)
        
        if tools:
            agent = create_openai_functions_agent(llm, tools, prompt)
            self.executor = AgentExecutor(
                agent=agent,
                tools=tools,
                verbose=verbose,
                max_iterations=5,
                handle_parsing_errors=True,
            )
        else:
            self.executor = None
    
    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute research task.
        
        Args:
            input_data: Must contain 'query' key
            
        Returns:
            Dictionary with research results
        """
        try:
            query = input_data.get("query", "")
            
            logger.info("Research agent executing", query=query)
            self.update_state(status=AgentStatus.THINKING)
            
            if self.executor:
                # Use agent with tools
                result = await self.executor.ainvoke({
                    "input": query,
                    "chat_history": input_data.get("chat_history", []),
                })
                output = result.get("output", "")
            else:
                # Direct LLM call without tools
                messages = [
                    ("system", RESEARCH_AGENT_SYSTEM),
                    ("human", query),
                ]
                response = await self.llm.ainvoke(messages)
                output = response.content
            
            self.update_state(
                status=AgentStatus.COMPLETED,
                final_output=output,
            )
            
            logger.info("Research agent completed", output_length=len(output))
            
            return {
                "agent_type": "research",
                "output": output,
                "success": True,
            }
            
        except Exception as e:
            error_msg = f"Research agent error: {str(e)}"
            logger.error("Research agent failed", error=str(e))
            
            self.update_state(
                status=AgentStatus.FAILED,
                error=error_msg,
            )
            
            return {
                "agent_type": "research",
                "output": None,
                "success": False,
                "error": error_msg,
            }
