"""Dependency injection for FastAPI."""
from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession

from ...application.use_cases import (
    CreateConversationUseCase,
    DeleteDocumentUseCase,
    IngestDocumentUseCase,
    QueryRAGUseCase,
)
from ...infrastructure.database import (
    PostgresChunkRepository,
    PostgresConversationRepository,
    PostgresDocumentRepository,
    get_db,
)
from ...infrastructure.embedding import OpenAIEmbeddingService
from ...infrastructure.llm import OpenAILLMService
from ...infrastructure.text_splitter import LangChainTextSplitter
from ...infrastructure.vector_store import PineconeVectorStore


# Service instances (singleton pattern)
_embedding_service = None
_llm_service = None
_text_splitter = None
_vector_store = None


def get_embedding_service() -> OpenAIEmbeddingService:
    """Get embedding service instance."""
    global _embedding_service
    if _embedding_service is None:
        _embedding_service = OpenAIEmbeddingService()
    return _embedding_service


def get_llm_service() -> OpenAILLMService:
    """Get LLM service instance."""
    global _llm_service
    if _llm_service is None:
        _llm_service = OpenAILLMService()
    return _llm_service


def get_text_splitter() -> LangChainTextSplitter:
    """Get text splitter instance."""
    global _text_splitter
    if _text_splitter is None:
        _text_splitter = LangChainTextSplitter()
    return _text_splitter


def get_vector_store() -> PineconeVectorStore:
    """Get vector store instance."""
    global _vector_store
    if _vector_store is None:
        _vector_store = PineconeVectorStore()
    return _vector_store


async def get_ingest_use_case(
    session: AsyncSession = None,
) -> IngestDocumentUseCase:
    """Get document ingestion use case.
    
    Args:
        session: Database session (injected by FastAPI)
        
    Returns:
        IngestDocumentUseCase instance
    """
    document_repo = PostgresDocumentRepository(session)
    chunk_repo = PostgresChunkRepository(session)
    
    return IngestDocumentUseCase(
        document_repo=document_repo,
        chunk_repo=chunk_repo,
        vector_store=get_vector_store(),
        text_splitter=get_text_splitter(),
        embedding_service=get_embedding_service(),
    )


async def get_query_use_case(
    session: AsyncSession = None,
) -> QueryRAGUseCase:
    """Get query use case.
    
    Args:
        session: Database session (injected by FastAPI)
        
    Returns:
        QueryRAGUseCase instance
    """
    conversation_repo = PostgresConversationRepository(session)
    
    return QueryRAGUseCase(
        vector_store=get_vector_store(),
        embedding_service=get_embedding_service(),
        llm_service=get_llm_service(),
        conversation_repo=conversation_repo,
    )


async def get_delete_use_case(
    session: AsyncSession = None,
) -> DeleteDocumentUseCase:
    """Get delete document use case.
    
    Args:
        session: Database session (injected by FastAPI)
        
    Returns:
        DeleteDocumentUseCase instance
    """
    document_repo = PostgresDocumentRepository(session)
    chunk_repo = PostgresChunkRepository(session)
    
    return DeleteDocumentUseCase(
        document_repo=document_repo,
        chunk_repo=chunk_repo,
        vector_store=get_vector_store(),
    )


async def get_conversation_use_case(
    session: AsyncSession = None,
) -> CreateConversationUseCase:
    """Get create conversation use case.
    
    Args:
        session: Database session (injected by FastAPI)
        
    Returns:
        CreateConversationUseCase instance
    """
    conversation_repo = PostgresConversationRepository(session)
    
    return CreateConversationUseCase(
        conversation_repo=conversation_repo,
    )
