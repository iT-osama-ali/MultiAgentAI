"""
Custom exceptions for the application.
"""


class AIAgentException(Exception):
    """Base exception for all agent-related errors."""
    pass


class LLMProviderError(AIAgentException):
    """Error with LLM provider (API key, rate limit, etc.)."""
    pass


class AgentExecutionError(AIAgentException):
    """Error during agent execution."""
    pass


class ToolExecutionError(AIAgentException):
    """Error during tool execution."""
    pass


class VectorStoreError(AIAgentException):
    """Error with vector database operations."""
    pass


class MemoryError(AIAgentException):
    """Error with memory operations."""
    pass


class DocumentProcessingError(AIAgentException):
    """Error processing documents."""
    pass


class InvalidModelError(AIAgentException):
    """Invalid model specified."""
    pass


class RateLimitExceeded(AIAgentException):
    """Rate limit exceeded."""
    pass
