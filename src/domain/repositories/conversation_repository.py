"""Conversation repository interface."""
from abc import ABC, abstractmethod
from typing import List, Optional
from uuid import UUID

from ..entities import Conversation, Message


class IConversationRepository(ABC):
    """Interface for conversation repository operations."""

    @abstractmethod
    async def create(self, conversation: Conversation) -> Conversation:
        """Create a new conversation.
        
        Args:
            conversation: Conversation to create
            
        Returns:
            Created conversation
        """
        pass

    @abstractmethod
    async def get_by_id(self, conversation_id: UUID) -> Optional[Conversation]:
        """Get conversation by ID.
        
        Args:
            conversation_id: Conversation identifier
            
        Returns:
            Conversation if found, None otherwise
        """
        pass

    @abstractmethod
    async def get_by_user_id(
        self, user_id: str, skip: int = 0, limit: int = 100
    ) -> List[Conversation]:
        """Get all conversations for a user.
        
        Args:
            user_id: User identifier
            skip: Number of conversations to skip
            limit: Maximum number to return
            
        Returns:
            List of conversations
        """
        pass

    @abstractmethod
    async def update(self, conversation: Conversation) -> Conversation:
        """Update a conversation.
        
        Args:
            conversation: Conversation with updated data
            
        Returns:
            Updated conversation
        """
        pass

    @abstractmethod
    async def delete(self, conversation_id: UUID) -> bool:
        """Delete a conversation.
        
        Args:
            conversation_id: Conversation identifier
            
        Returns:
            True if deleted, False if not found
        """
        pass

    @abstractmethod
    async def add_message(self, conversation_id: UUID, message: Message) -> Message:
        """Add a message to a conversation.
        
        Args:
            conversation_id: Conversation identifier
            message: Message to add
            
        Returns:
            Created message
        """
        pass

    @abstractmethod
    async def get_messages(
        self, conversation_id: UUID, limit: int = 50
    ) -> List[Message]:
        """Get messages for a conversation.
        
        Args:
            conversation_id: Conversation identifier
            limit: Maximum number of messages
            
        Returns:
            List of messages
        """
        pass
