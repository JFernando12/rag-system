"""Conversation management endpoints."""
import logging
from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from ....application.dtos import ConversationResponse, MessageResponse
from ....infrastructure.database import PostgresConversationRepository, get_db

router = APIRouter(prefix="/conversations", tags=["conversations"])
logger = logging.getLogger(__name__)


@router.post("/", response_model=ConversationResponse, status_code=status.HTTP_201_CREATED)
async def create_conversation(
    user_id: Optional[str] = None,
    title: Optional[str] = None,
    session: AsyncSession = Depends(get_db),
) -> ConversationResponse:
    """Create a new conversation."""
    from ....api.v1.dependencies import get_conversation_use_case
    
    use_case = await get_conversation_use_case(session)
    conversation = await use_case.execute(user_id=user_id, title=title)
    
    return ConversationResponse(
        id=conversation.id,
        title=conversation.title,
        user_id=conversation.user_id,
        created_at=conversation.created_at,
        updated_at=conversation.updated_at,
        message_count=len(conversation.messages),
    )


@router.get("/{conversation_id}", response_model=ConversationResponse)
async def get_conversation(
    conversation_id: UUID,
    session: AsyncSession = Depends(get_db),
) -> ConversationResponse:
    """Get a conversation by ID."""
    conversation_repo = PostgresConversationRepository(session)
    conversation = await conversation_repo.get_by_id(conversation_id)
    
    if not conversation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Conversation {conversation_id} not found",
        )
    
    return ConversationResponse(
        id=conversation.id,
        title=conversation.title,
        user_id=conversation.user_id,
        created_at=conversation.created_at,
        updated_at=conversation.updated_at,
        message_count=len(conversation.messages),
    )


@router.get("/{conversation_id}/messages", response_model=List[MessageResponse])
async def get_conversation_messages(
    conversation_id: UUID,
    limit: int = 50,
    session: AsyncSession = Depends(get_db),
) -> List[MessageResponse]:
    """Get messages for a conversation."""
    conversation_repo = PostgresConversationRepository(session)
    messages = await conversation_repo.get_messages(conversation_id, limit=limit)
    
    return [
        MessageResponse(
            id=msg.id,
            conversation_id=msg.conversation_id,
            role=msg.role.value,
            content=msg.content,
            sources=msg.sources,
            created_at=msg.created_at,
        )
        for msg in messages
    ]


@router.get("/user/{user_id}", response_model=List[ConversationResponse])
async def get_user_conversations(
    user_id: str,
    skip: int = 0,
    limit: int = 100,
    session: AsyncSession = Depends(get_db),
) -> List[ConversationResponse]:
    """Get all conversations for a user."""
    conversation_repo = PostgresConversationRepository(session)
    conversations = await conversation_repo.get_by_user_id(
        user_id=user_id,
        skip=skip,
        limit=limit,
    )
    
    return [
        ConversationResponse(
            id=conv.id,
            title=conv.title,
            user_id=conv.user_id,
            created_at=conv.created_at,
            updated_at=conv.updated_at,
            message_count=len(conv.messages),
        )
        for conv in conversations
    ]


@router.delete("/{conversation_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_conversation(
    conversation_id: UUID,
    session: AsyncSession = Depends(get_db),
) -> None:
    """Delete a conversation."""
    conversation_repo = PostgresConversationRepository(session)
    deleted = await conversation_repo.delete(conversation_id)
    
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Conversation {conversation_id} not found",
        )
