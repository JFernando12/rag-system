"""Message entity for conversation messages."""
from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional
from uuid import UUID

from .base import Entity


class MessageRole(str, Enum):
    """Enum for message roles."""
    
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"


class Message(Entity):
    """Represents a message in a conversation."""

    def __init__(
        self,
        conversation_id: UUID,
        role: MessageRole,
        content: str,
        id: Optional[UUID] = None,
        metadata: Optional[Dict[str, any]] = None,
        sources: Optional[List[str]] = None,
        created_at: Optional[datetime] = None,
    ) -> None:
        """Initialize a message.
        
        Args:
            conversation_id: ID of the parent conversation
            role: Role of the message sender
            content: Message content
            id: Unique identifier
            metadata: Additional metadata (e.g., model used, tokens)
            sources: Source document IDs used for RAG response
            created_at: Creation timestamp
        """
        super().__init__(id)
        self._conversation_id = conversation_id
        self._role = role
        self._content = content
        self._metadata = metadata or {}
        self._sources = sources or []
        
        if created_at:
            self._created_at = created_at

    @property
    def conversation_id(self) -> UUID:
        """Get conversation ID."""
        return self._conversation_id

    @property
    def role(self) -> MessageRole:
        """Get message role."""
        return self._role

    @property
    def content(self) -> str:
        """Get message content."""
        return self._content

    @property
    def metadata(self) -> Dict[str, any]:
        """Get message metadata."""
        return self._metadata.copy()

    @property
    def sources(self) -> List[str]:
        """Get source document IDs."""
        return self._sources.copy()

    def to_dict(self) -> Dict[str, str]:
        """Convert to dictionary format for LLM.
        
        Returns:
            Dictionary with role and content
        """
        return {"role": self.role.value, "content": self.content}

    def __repr__(self) -> str:
        """String representation."""
        content_preview = self.content[:50] + "..." if len(self.content) > 50 else self.content
        return f"Message(id={self.id}, role={self.role.value}, content='{content_preview}')"
