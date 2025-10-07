"""Repository interfaces."""
from .chunk_repository import IChunkRepository
from .conversation_repository import IConversationRepository
from .document_repository import IDocumentRepository
from .vector_store_repository import IVectorStoreRepository

__all__ = [
    "IDocumentRepository",
    "IChunkRepository",
    "IConversationRepository",
    "IVectorStoreRepository",
]
