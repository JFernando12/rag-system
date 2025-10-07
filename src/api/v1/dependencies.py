"""FastAPI dependency injection."""
from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession

from ...domain.interfaces import (
    IDocumentRepository,
    IChunkRepository,
    IConversationRepository,
    IVectorStoreRepository,
    IEmbeddingService,
    ILLMService,
    ITextSplitterService,
)
from ...infrastructure.database.repositories import (
    PostgresDocumentRepository,
    PostgresChunkRepository,
    PostgresConversationRepository,
)
from ...infrastructure.vector_store import PineconeVectorStore
from ...infrastructure.llm import OpenAILLMService
from ...infrastructure.embedding import OpenAIEmbeddingService
from ...infrastructure.text_splitter import LangChainTextSplitter
from ...application.use_cases import (
    IngestDocumentUseCase,
    QueryRAGUseCase,
    DeleteDocumentUseCase,
    CreateConversationUseCase,
)
from ...core.config import get_settings


def get_embedding_service() -> IEmbeddingService:
    """Get embedding service instance."""
    settings = get_settings()
    return OpenAIEmbeddingService(
        api_key=settings.OPENAI_API_KEY,
        model=settings.OPENAI_EMBEDDING_MODEL,
    )


def get_llm_service() -> ILLMService:
    """Get LLM service instance."""
    settings = get_settings()
    return OpenAILLMService(
        api_key=settings.OPENAI_API_KEY,
        model=settings.OPENAI_MODEL,
    )


def get_text_splitter() -> ITextSplitterService:
    """Get text splitter service instance."""
    return LangChainTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
    )


def get_vector_store() -> IVectorStoreRepository:
    """Get vector store instance."""
    settings = get_settings()
    return PineconeVectorStore(
        api_key=settings.PINECONE_API_KEY,
        environment=settings.PINECONE_ENVIRONMENT,
        index_name=settings.PINECONE_INDEX_NAME,
    )


async def get_document_repository(
    session: AsyncSession,
) -> AsyncGenerator[IDocumentRepository, None]:
    """Get document repository instance."""
    yield PostgresDocumentRepository(session)


async def get_chunk_repository(
    session: AsyncSession,
) -> IChunkRepository:
    """Get chunk repository instance."""
    return PostgresChunkRepository(session)


async def get_conversation_repository(
    session: AsyncSession,
) -> IConversationRepository:
    """Get conversation repository instance."""
    return PostgresConversationRepository(session)


async def get_ingest_use_case(
    session: AsyncSession,
) -> IngestDocumentUseCase:
    """Get ingest document use case."""
    document_repo = PostgresDocumentRepository(session)
    chunk_repo = PostgresChunkRepository(session)
    embedding_service = get_embedding_service()
    text_splitter = get_text_splitter()
    vector_store = get_vector_store()
    
    return IngestDocumentUseCase(
        document_repository=document_repo,
        chunk_repository=chunk_repo,
        embedding_service=embedding_service,
        text_splitter=text_splitter,
        vector_store=vector_store,
    )


async def get_query_use_case(
    session: AsyncSession,
) -> QueryRAGUseCase:
    """Get query RAG use case."""
    chunk_repo = PostgresChunkRepository(session)
    conversation_repo = PostgresConversationRepository(session)
    embedding_service = get_embedding_service()
    llm_service = get_llm_service()
    vector_store = get_vector_store()
    
    return QueryRAGUseCase(
        chunk_repository=chunk_repo,
        conversation_repository=conversation_repo,
        embedding_service=embedding_service,
        llm_service=llm_service,
        vector_store=vector_store,
    )


async def get_delete_document_use_case(
    session: AsyncSession,
) -> DeleteDocumentUseCase:
    """Get delete document use case."""
    document_repo = PostgresDocumentRepository(session)
    chunk_repo = PostgresChunkRepository(session)
    vector_store = get_vector_store()
    
    return DeleteDocumentUseCase(
        document_repository=document_repo,
        chunk_repository=chunk_repo,
        vector_store=vector_store,
    )


async def get_create_conversation_use_case(
    session: AsyncSession,
) -> CreateConversationUseCase:
    """Get create conversation use case."""
    conversation_repo = PostgresConversationRepository(session)
    
    return CreateConversationUseCase(
        conversation_repository=conversation_repo,
    )
