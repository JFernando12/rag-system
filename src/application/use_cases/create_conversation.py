"""Create conversation use case."""
import logging
from typing import Optional

from ...domain.entities import Conversation
from ...domain.repositories import IConversationRepository

logger = logging.getLogger(__name__)


class CreateConversationUseCase:
    """Use case for creating a new conversation."""

    def __init__(self, conversation_repo: IConversationRepository) -> None:
        """Initialize use case with dependencies.
        
        Args:
            conversation_repo: Conversation repository
        """
        self.conversation_repo = conversation_repo

    async def execute(
        self, user_id: Optional[str] = None, title: Optional[str] = None
    ) -> Conversation:
        """Create a new conversation.
        
        Args:
            user_id: Optional user identifier
            title: Optional conversation title
            
        Returns:
            Created conversation
        """
        logger.info(f"Creating new conversation for user: {user_id}")
        
        conversation = Conversation(
            user_id=user_id,
            title=title or "New Conversation",
        )
        
        conversation = await self.conversation_repo.create(conversation)
        logger.info(f"Created conversation {conversation.id}")
        
        return conversation
