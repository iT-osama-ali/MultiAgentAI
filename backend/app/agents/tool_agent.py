"""
Tool agent for executing specific tools.
"""
from typing import Dict, Any, List

from langchain.agents import AgentExecutor, create_openai_functions_agent
from langchain_core.language_models import BaseChatModel

from app.agents.base import BaseAgent
from app.models.agent import AgentType, AgentStatus, ToolCall
from app.core.prompt_templates import TOOL_AGENT_SYSTEM, CHAT_TEMPLATE
from app.utils.logger import get_logger

logger = get_logger(__name__)


class ToolAgent(BaseAgent):
    """Agent specialized in tool execution."""
    
    def __init__(
        self,
        llm: BaseChatModel,
        tools: List,
        verbose: bool = False,
    ):
        """Initialize tool agent."""
        super().__init__(
            agent_type=AgentType.TOOL,
            llm=llm,
            tools=tools,
            verbose=verbose,
        )
        
        # Format tool names for prompt
        tool_names = [tool.name for tool in tools]
        system_prompt = TOOL_AGENT_SYSTEM.format(tools=", ".join(tool_names))
        
        # Create agent executor
        prompt = CHAT_TEMPLATE.partial(system_prompt=system_prompt)
        agent = create_openai_functions_agent(llm, tools, prompt)
        
        self.executor = AgentExecutor(
            agent=agent,
            tools=tools,
            verbose=verbose,
            max_iterations=3,
            handle_parsing_errors=True,
        )
    
    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute tool-based task.
        
        Args:
            input_data: Must contain 'query' key
            
        Returns:
            Dictionary with tool execution results
        """
        try:
            query = input_data.get("query", "")
            
            logger.info("Tool agent executing", query=query)
            self.update_state(status=AgentStatus.EXECUTING)
            
            # Execute with tools
            result = await self.executor.ainvoke({
                "input": query,
                "chat_history": input_data.get("chat_history", []),
            })
            
            output = result.get("output", "")
            
            # Track tool calls (simplified - in production, parse from intermediate steps)
            tool_calls = []
            if "intermediate_steps" in result:
                for step in result["intermediate_steps"]:
                    if len(step) >= 2:
                        action, observation = step[0], step[1]
                        tool_calls.append(
                            ToolCall(
                                tool_name=action.tool,
                                tool_input=action.tool_input,
                                tool_output=observation,
                                success=True,
                            )
                        )
            
            self.update_state(
                status=AgentStatus.COMPLETED,
                final_output=output,
                tool_calls=tool_calls,
            )
            
            logger.info(
                "Tool agent completed",
                output_length=len(output),
                tools_used=len(tool_calls)
            )
            
            return {
                "agent_type": "tool",
                "output": output,
                "tool_calls": [tc.dict() for tc in tool_calls],
                "success": True,
            }
            
        except Exception as e:
            error_msg = f"Tool agent error: {str(e)}"
            logger.error("Tool agent failed", error=str(e))
            
            self.update_state(
                status=AgentStatus.FAILED,
                error=error_msg,
            )
            
            return {
                "agent_type": "tool",
                "output": None,
                "success": False,
                "error": error_msg,
            }
