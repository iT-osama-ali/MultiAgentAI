"""
LangGraph-based orchestrator for multi-agent coordination.
"""
from typing import Dict, Any, List, TypedDict, Annotated
import operator

from langgraph.graph import StateGraph, END
from langchain_core.language_models import BaseChatModel

from app.agents.research_agent import ResearchAgent
from app.agents.tool_agent import ToolAgent
from app.agents.summarizer_agent import SummarizerAgent
from app.models.chat import AgentStep
from app.utils.logger import get_logger

logger = get_logger(__name__)


class AgentState(TypedDict):
    """State passed between agents in the graph."""
    query: str
    chat_history: List
    use_tools: bool
    use_rag: bool
    current_agent: str
    messages: Annotated[List[str], operator.add]
    agent_outputs: Dict[str, Any]
    final_output: str
    reasoning_steps: Annotated[List[Dict], operator.add]
    error: str


class MultiAgentOrchestrator:
    """Orchestrates multiple agents using LangGraph."""
    
    def __init__(
        self,
        llm: BaseChatModel,
        tools: List,
        verbose: bool = False,
    ):
        """
        Initialize orchestrator.
        
        Args:
            llm: Language model instance
            tools: List of available tools
            verbose: Enable verbose logging
        """
        self.llm = llm
        self.tools = tools
        self.verbose = verbose
        
        # Initialize agents
        self.research_agent = ResearchAgent(llm, tools, verbose)
        self.tool_agent = ToolAgent(llm, tools, verbose)
        self.summarizer_agent = SummarizerAgent(llm, verbose)
        
        # Build the graph
        self.graph = self._build_graph()
    
    def _build_graph(self) -> StateGraph:
        """Build the agent coordination graph."""
        workflow = StateGraph(AgentState)
        
        # Add nodes for each agent
        workflow.add_node("router", self._route_query)
        workflow.add_node("research", self._run_research)
        workflow.add_node("tool_execution", self._run_tools)
        workflow.add_node("summarize", self._run_summarizer)
        workflow.add_node("finalize", self._finalize_response)
        
        # Define edges
        workflow.set_entry_point("router")
        
        # Router decides which agent(s) to use
        workflow.add_conditional_edges(
            "router",
            self._should_use_tools,
            {
                "tools": "tool_execution",
                "research": "research",
                "direct": "finalize",
            }
        )
        
        # After tool execution, go to research
        workflow.add_edge("tool_execution", "research")
        
        # After research, check if we need summarization
        workflow.add_conditional_edges(
            "research",
            self._should_summarize,
            {
                "summarize": "summarize",
                "finalize": "finalize",
            }
        )
        
        # After summarization, finalize
        workflow.add_edge("summarize", "finalize")
        
        # Finalize ends the workflow
        workflow.add_edge("finalize", END)
        
        return workflow.compile()
    
    async def _route_query(self, state: AgentState) -> AgentState:
        """Analyze query and determine routing."""
        logger.info("Routing query", query=state["query"])
        
        state["messages"].append("Analyzing query and determining approach...")
        state["current_agent"] = "router"
        
        # Simple routing logic - can be enhanced with LLM-based routing
        query_lower = state["query"].lower()
        
        # Check for calculation keywords
        calc_keywords = ["calculate", "compute", "math", "+", "-", "*", "/"]
        needs_calc = any(kw in query_lower for kw in calc_keywords)
        
        # Check for search keywords
        search_keywords = ["search", "find", "look up", "what is", "who is"]
        needs_search = any(kw in query_lower for kw in search_keywords)
        
        if needs_calc or needs_search:
            state["use_tools"] = True
        
        return state
    
    def _should_use_tools(self, state: AgentState) -> str:
        """Decide if tools are needed."""
        if state.get("use_tools", False):
            return "tools"
        elif len(state["query"]) > 100:  # Long query might need research
            return "research"
        else:
            return "direct"
    
    async def _run_tools(self, state: AgentState) -> AgentState:
        """Execute tool agent."""
        logger.info("Running tool agent")
        
        state["messages"].append("Executing tools...")
        state["current_agent"] = "tool"
        
        result = await self.tool_agent.execute({
            "query": state["query"],
            "chat_history": state.get("chat_history", []),
        })
        
        state["agent_outputs"]["tool"] = result
        
        # Add reasoning step
        state["reasoning_steps"].append({
            "step_number": len(state["reasoning_steps"]) + 1,
            "agent_name": "Tool Agent",
            "action": "Tool Execution",
            "observation": result.get("output", ""),
            "tool_used": ", ".join([tc["tool_name"] for tc in result.get("tool_calls", [])]),
        })
        
        return state
    
    async def _run_research(self, state: AgentState) -> AgentState:
        """Execute research agent."""
        logger.info("Running research agent")
        
        state["messages"].append("Researching and analyzing...")
        state["current_agent"] = "research"
        
        # Combine query with tool results if available
        query = state["query"]
        if "tool" in state["agent_outputs"]:
            tool_output = state["agent_outputs"]["tool"].get("output", "")
            query = f"{state['query']}\n\nAdditional context from tools:\n{tool_output}"
        
        result = await self.research_agent.execute({
            "query": query,
            "chat_history": state.get("chat_history", []),
        })
        
        state["agent_outputs"]["research"] = result
        
        # Add reasoning step
        state["reasoning_steps"].append({
            "step_number": len(state["reasoning_steps"]) + 1,
            "agent_name": "Research Agent",
            "action": "Research & Analysis",
            "observation": result.get("output", "")[:200] + "...",
        })
        
        return state
    
    def _should_summarize(self, state: AgentState) -> str:
        """Decide if summarization is needed."""
        research_output = state["agent_outputs"].get("research", {}).get("output", "")
        
        # Summarize if output is long
        if len(research_output) > 500:
            return "summarize"
        return "finalize"
    
    async def _run_summarizer(self, state: AgentState) -> AgentState:
        """Execute summarizer agent."""
        logger.info("Running summarizer agent")
        
        state["messages"].append("Summarizing results...")
        state["current_agent"] = "summarizer"
        
        research_output = state["agent_outputs"].get("research", {}).get("output", "")
        
        result = await self.summarizer_agent.execute({
            "text": research_output,
            "max_length": 200,
        })
        
        state["agent_outputs"]["summarizer"] = result
        
        # Add reasoning step
        state["reasoning_steps"].append({
            "step_number": len(state["reasoning_steps"]) + 1,
            "agent_name": "Summarizer Agent",
            "action": "Summarization",
            "observation": f"Condensed {result.get('original_length', 0)} chars to {result.get('summary_length', 0)} chars",
        })
        
        return state
    
    async def _finalize_response(self, state: AgentState) -> AgentState:
        """Finalize and format the response."""
        logger.info("Finalizing response")
        
        state["messages"].append("Finalizing response...")
        
        # Determine final output based on what agents ran
        if "summarizer" in state["agent_outputs"]:
            final_output = state["agent_outputs"]["summarizer"].get("output", "")
        elif "research" in state["agent_outputs"]:
            final_output = state["agent_outputs"]["research"].get("output", "")
        elif "tool" in state["agent_outputs"]:
            final_output = state["agent_outputs"]["tool"].get("output", "")
        else:
            # Direct response
            messages = [("human", state["query"])]
            response = await self.llm.ainvoke(messages)
            final_output = response.content
        
        state["final_output"] = final_output
        
        return state
    
    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the multi-agent workflow.
        
        Args:
            input_data: Input containing query and options
            
        Returns:
            Dictionary with final output and reasoning steps
        """
        try:
            # Initialize state
            initial_state: AgentState = {
                "query": input_data.get("query", ""),
                "chat_history": input_data.get("chat_history", []),
                "use_tools": input_data.get("use_tools", True),
                "use_rag": input_data.get("use_rag", False),
                "current_agent": "",
                "messages": [],
                "agent_outputs": {},
                "final_output": "",
                "reasoning_steps": [],
                "error": "",
            }
            
            logger.info("Starting multi-agent orchestration", query=initial_state["query"])
            
            # Execute the graph
            final_state = await self.graph.ainvoke(initial_state)
            
            logger.info(
                "Orchestration completed",
                agents_used=len(final_state["agent_outputs"]),
                steps=len(final_state["reasoning_steps"])
            )
            
            return {
                "output": final_state["final_output"],
                "reasoning_steps": final_state["reasoning_steps"],
                "agents_used": list(final_state["agent_outputs"].keys()),
                "success": True,
            }
            
        except Exception as e:
            error_msg = f"Orchestration error: {str(e)}"
            logger.error("Orchestration failed", error=str(e))
            
            return {
                "output": "I encountered an error processing your request.",
                "reasoning_steps": [],
                "agents_used": [],
                "success": False,
                "error": error_msg,
            }
