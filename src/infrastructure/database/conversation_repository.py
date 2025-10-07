"""PostgreSQL implementation of Conversation repository."""
from typing import List, Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from ...domain.entities import Conversation, Message, MessageRole
from ...domain.repositories import IConversationRepository
from .models import ConversationModel, MessageModel


class PostgresConversationRepository(IConversationRepository):
    """PostgreSQL implementation of conversation repository."""

    def __init__(self, session: AsyncSession) -> None:
        """Initialize repository with database session.
        
        Args:
            session: SQLAlchemy async session
        """
        self.session = session

    async def create(self, conversation: Conversation) -> Conversation:
        """Create a new conversation."""
        db_conversation = ConversationModel(
            id=conversation.id,
            user_id=conversation.user_id,
            title=conversation.title,
        )
        self.session.add(db_conversation)
        await self.session.commit()
        await self.session.refresh(db_conversation)
        return self._to_entity(db_conversation)

    async def get_by_id(self, conversation_id: UUID) -> Optional[Conversation]:
        """Get conversation by ID."""
        stmt = (
            select(ConversationModel)
            .options(selectinload(ConversationModel.messages))
            .where(ConversationModel.id == conversation_id)
        )
        result = await self.session.execute(stmt)
        db_conversation = result.scalar_one_or_none()
        return self._to_entity(db_conversation) if db_conversation else None

    async def get_by_user_id(
        self, user_id: str, skip: int = 0, limit: int = 100
    ) -> List[Conversation]:
        """Get all conversations for a user."""
        stmt = (
            select(ConversationModel)
            .where(ConversationModel.user_id == user_id)
            .order_by(ConversationModel.updated_at.desc())
            .offset(skip)
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        db_conversations = result.scalars().all()
        return [self._to_entity(conv) for conv in db_conversations]

    async def update(self, conversation: Conversation) -> Conversation:
        """Update a conversation."""
        stmt = select(ConversationModel).where(ConversationModel.id == conversation.id)
        result = await self.session.execute(stmt)
        db_conversation = result.scalar_one_or_none()
        
        if not db_conversation:
            raise ValueError(f"Conversation {conversation.id} not found")
        
        db_conversation.title = conversation.title
        
        await self.session.commit()
        await self.session.refresh(db_conversation)
        return self._to_entity(db_conversation)

    async def delete(self, conversation_id: UUID) -> bool:
        """Delete a conversation."""
        stmt = select(ConversationModel).where(ConversationModel.id == conversation_id)
        result = await self.session.execute(stmt)
        db_conversation = result.scalar_one_or_none()
        
        if not db_conversation:
            return False
        
        await self.session.delete(db_conversation)
        await self.session.commit()
        return True

    async def add_message(self, conversation_id: UUID, message: Message) -> Message:
        """Add a message to a conversation."""
        db_message = MessageModel(
            id=message.id,
            conversation_id=conversation_id,
            role=message.role.value,
            content=message.content,
            metadata=message.metadata,
            sources=message.sources,
        )
        self.session.add(db_message)
        await self.session.commit()
        await self.session.refresh(db_message)
        return self._message_to_entity(db_message)

    async def get_messages(
        self, conversation_id: UUID, limit: int = 50
    ) -> List[Message]:
        """Get messages for a conversation."""
        stmt = (
            select(MessageModel)
            .where(MessageModel.conversation_id == conversation_id)
            .order_by(MessageModel.created_at.asc())
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        db_messages = result.scalars().all()
        return [self._message_to_entity(msg) for msg in db_messages]

    @staticmethod
    def _to_entity(db_conversation: ConversationModel) -> Conversation:
        """Convert database model to domain entity."""
        messages = []
        if hasattr(db_conversation, "messages") and db_conversation.messages:
            messages = [
                PostgresConversationRepository._message_to_entity(msg)
                for msg in db_conversation.messages
            ]
        
        return Conversation(
            id=db_conversation.id,
            user_id=db_conversation.user_id,
            title=db_conversation.title,
            messages=messages,
            created_at=db_conversation.created_at,
            updated_at=db_conversation.updated_at,
        )

    @staticmethod
    def _message_to_entity(db_message: MessageModel) -> Message:
        """Convert message model to entity."""
        return Message(
            id=db_message.id,
            conversation_id=db_message.conversation_id,
            role=MessageRole(db_message.role),
            content=db_message.content,
            metadata=db_message.metadata,
            sources=db_message.sources,
            created_at=db_message.created_at,
        )
