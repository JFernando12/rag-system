"""Conversation entity for tracking chat sessions."""
from datetime import datetime
from typing import List, Optional
from uuid import UUID

from .base import Entity
from .message import Message


class Conversation(Entity):
    """Represents a conversation session."""

    def __init__(
        self,
        user_id: Optional[str] = None,
        title: Optional[str] = None,
        id: Optional[UUID] = None,
        messages: Optional[List[Message]] = None,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None,
    ) -> None:
        """Initialize a conversation.
        
        Args:
            user_id: ID of the user (optional for anonymous)
            title: Conversation title
            id: Unique identifier
            messages: List of messages in the conversation
            created_at: Creation timestamp
            updated_at: Last update timestamp
        """
        super().__init__(id)
        self._user_id = user_id
        self._title = title or "New Conversation"
        self._messages: List[Message] = messages or []
        
        if created_at:
            self._created_at = created_at
        if updated_at:
            self._updated_at = updated_at

    @property
    def user_id(self) -> Optional[str]:
        """Get user ID."""
        return self._user_id

    @property
    def title(self) -> str:
        """Get conversation title."""
        return self._title

    @property
    def messages(self) -> List[Message]:
        """Get all messages."""
        return self._messages.copy()

    def add_message(self, message: Message) -> None:
        """Add a message to the conversation.
        
        Args:
            message: Message to add
        """
        self._messages.append(message)
        self._updated_at = datetime.utcnow()

    def get_context(self, max_messages: int = 10) -> List[Message]:
        """Get recent messages for context.
        
        Args:
            max_messages: Maximum number of messages to retrieve
            
        Returns:
            List of recent messages
        """
        return self._messages[-max_messages:]

    def set_title(self, title: str) -> None:
        """Update conversation title.
        
        Args:
            title: New title
        """
        self._title = title
        self._updated_at = datetime.utcnow()

    def __repr__(self) -> str:
        """String representation."""
        return f"Conversation(id={self.id}, title={self.title}, messages={len(self._messages)})"
