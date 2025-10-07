"""Data Transfer Objects (DTOs) for API requests and responses."""
from datetime import datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, Field


class DocumentIngestRequest(BaseModel):
    """Request model for document ingestion."""
    
    content: str = Field(..., description="Document content")
    source: str = Field(..., description="Document source")
    metadata: dict = Field(default_factory=dict, description="Additional metadata")


class DocumentResponse(BaseModel):
    """Response model for document."""
    
    id: UUID
    source: str
    metadata: dict
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class QueryRequest(BaseModel):
    """Request model for RAG query."""
    
    query: str = Field(..., min_length=1, description="User query")
    conversation_id: Optional[UUID] = Field(None, description="Conversation ID for context")
    top_k: int = Field(5, ge=1, le=20, description="Number of results to retrieve")
    temperature: float = Field(0.7, ge=0.0, le=2.0, description="LLM temperature")
    max_tokens: int = Field(1000, ge=1, le=4000, description="Maximum tokens to generate")


class SourceDocument(BaseModel):
    """Source document in response."""
    
    chunk_id: UUID
    document_id: UUID
    content: str
    score: float
    source: Optional[str] = None


class QueryResponse(BaseModel):
    """Response model for RAG query."""
    
    answer: str
    sources: List[SourceDocument]
    conversation_id: Optional[UUID] = None
    metadata: dict = Field(default_factory=dict)


class ConversationResponse(BaseModel):
    """Response model for conversation."""
    
    id: UUID
    title: str
    user_id: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    message_count: int = 0

    class Config:
        from_attributes = True


class MessageResponse(BaseModel):
    """Response model for message."""
    
    id: UUID
    conversation_id: UUID
    role: str
    content: str
    sources: List[str] = Field(default_factory=list)
    created_at: datetime

    class Config:
        from_attributes = True
