"""
Agent management and debugging endpoints.
"""
from fastapi import APIRouter, Depends
from typing import Dict, Any

from app.config import Settings, get_settings

router = APIRouter()


@router.get("/agents")
async def list_agents() -> Dict[str, Any]:
    """List available agents and their capabilities."""
    return {
        "agents": [
            {
                "type": "research",
                "name": "Research Agent",
                "description": "Specialized in information gathering and analysis",
                "capabilities": ["research", "analysis", "synthesis"],
            },
            {
                "type": "tool",
                "name": "Tool Agent",
                "description": "Executes specific tools and functions",
                "capabilities": ["calculator", "web_search", "document_retrieval"],
            },
            {
                "type": "summarizer",
                "name": "Summarizer Agent",
                "description": "Condenses information into concise summaries",
                "capabilities": ["summarization", "key_points_extraction"],
            },
            {
                "type": "orchestrator",
                "name": "Orchestrator",
                "description": "Coordinates multiple agents using LangGraph",
                "capabilities": ["multi_agent_coordination", "workflow_management"],
            },
        ]
    }


@router.get("/agents/tools")
async def list_tools() -> Dict[str, Any]:
    """List available tools."""
    return {
        "tools": [
            {
                "name": "calculator",
                "description": "Performs mathematical calculations",
                "input": "Mathematical expression as string",
            },
            {
                "name": "web_search",
                "description": "Searches the web for information",
                "input": "Search query string",
            },
            {
                "name": "document_retriever",
                "description": "Retrieves relevant information from uploaded documents",
                "input": "Search query or question",
            },
        ]
    }
