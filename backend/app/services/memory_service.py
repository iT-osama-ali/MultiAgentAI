"""
Memory service for managing conversation history and context.
"""
from typing import List, Dict, Optional
from datetime import datetime
from collections import defaultdict

from langchain.memory import ConversationBufferWindowMemory
from langchain_core.messages import HumanMessage, AIMessage, BaseMessage

from app.config import Settings
from app.models.chat import ChatMessage, MessageRole
from app.utils.logger import get_logger

logger = get_logger(__name__)


class MemoryService:
    """Service for managing conversation memory."""
    
    def __init__(self, settings: Settings):
        """Initialize memory service."""
        self.settings = settings
        # Store memories per session
        self._session_memories: Dict[str, ConversationBufferWindowMemory] = {}
        # Store full chat history per session
        self._chat_histories: Dict[str, List[ChatMessage]] = defaultdict(list)
    
    def get_memory(self, session_id: str) -> ConversationBufferWindowMemory:
        """
        Get or create memory for a session.
        
        Args:
            session_id: Session identifier
            
        Returns:
            ConversationBufferWindowMemory instance
        """
        if session_id not in self._session_memories:
            logger.info("Creating new memory", session_id=session_id)
            self._session_memories[session_id] = ConversationBufferWindowMemory(
                k=self.settings.memory_window_size,
                return_messages=True,
                memory_key="chat_history",
            )
        return self._session_memories[session_id]
    
    def add_message(
        self,
        session_id: str,
        role: MessageRole,
        content: str,
        metadata: Optional[Dict] = None
    ) -> None:
        """
        Add a message to session history.
        
        Args:
            session_id: Session identifier
            role: Message role (user/assistant)
            content: Message content
            metadata: Optional metadata
        """
        message = ChatMessage(
            role=role,
            content=content,
            metadata=metadata or {}
        )
        
        # Add to full history
        self._chat_histories[session_id].append(message)
        
        # Add to LangChain memory
        memory = self.get_memory(session_id)
        if role == MessageRole.USER:
            memory.chat_memory.add_user_message(content)
        elif role == MessageRole.ASSISTANT:
            memory.chat_memory.add_ai_message(content)
        
        logger.debug(
            "Message added to memory",
            session_id=session_id,
            role=role,
            content_length=len(content)
        )
    
    def get_chat_history(self, session_id: str) -> List[ChatMessage]:
        """
        Get full chat history for a session.
        
        Args:
            session_id: Session identifier
            
        Returns:
            List of chat messages
        """
        return self._chat_histories.get(session_id, [])
    
    def get_recent_messages(
        self,
        session_id: str,
        limit: Optional[int] = None
    ) -> List[BaseMessage]:
        """
        Get recent messages from memory.
        
        Args:
            session_id: Session identifier
            limit: Optional limit on number of messages
            
        Returns:
            List of LangChain messages
        """
        memory = self.get_memory(session_id)
        messages = memory.chat_memory.messages
        
        if limit:
            messages = messages[-limit:]
        
        return messages
    
    def clear_session(self, session_id: str) -> None:
        """
        Clear memory for a session.
        
        Args:
            session_id: Session identifier
        """
        if session_id in self._session_memories:
            self._session_memories[session_id].clear()
            del self._session_memories[session_id]
        
        if session_id in self._chat_histories:
            del self._chat_histories[session_id]
        
        logger.info("Session memory cleared", session_id=session_id)
    
    def get_session_summary(self, session_id: str) -> Dict:
        """
        Get summary statistics for a session.
        
        Args:
            session_id: Session identifier
            
        Returns:
            Dictionary with session stats
        """
        history = self.get_chat_history(session_id)
        
        return {
            "session_id": session_id,
            "total_messages": len(history),
            "user_messages": sum(1 for m in history if m.role == MessageRole.USER),
            "assistant_messages": sum(1 for m in history if m.role == MessageRole.ASSISTANT),
            "created_at": history[0].timestamp if history else None,
            "last_activity": history[-1].timestamp if history else None,
        }
    
    def get_context_string(self, session_id: str, max_messages: int = 5) -> str:
        """
        Get formatted context string for prompts.
        
        Args:
            session_id: Session identifier
            max_messages: Maximum number of recent messages
            
        Returns:
            Formatted context string
        """
        history = self.get_chat_history(session_id)
        recent = history[-max_messages:] if len(history) > max_messages else history
        
        context_parts = []
        for msg in recent:
            role_label = "User" if msg.role == MessageRole.USER else "Assistant"
            context_parts.append(f"{role_label}: {msg.content}")
        
        return "\n".join(context_parts)
