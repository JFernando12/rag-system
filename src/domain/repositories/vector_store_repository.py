"""Vector store repository interface."""
from abc import ABC, abstractmethod
from typing import List
from uuid import UUID

from ..entities import Chunk
from ..value_objects import SearchResult


class IVectorStoreRepository(ABC):
    """Interface for vector store operations (Pinecone)."""

    @abstractmethod
    async def upsert_chunk(self, chunk: Chunk, embedding: List[float]) -> str:
        """Insert or update a chunk with its embedding.
        
        Args:
            chunk: Chunk to upsert
            embedding: Vector embedding
            
        Returns:
            Vector ID in the store
        """
        pass

    @abstractmethod
    async def upsert_chunks(
        self, chunks: List[Chunk], embeddings: List[List[float]]
    ) -> List[str]:
        """Insert or update multiple chunks with embeddings.
        
        Args:
            chunks: List of chunks
            embeddings: List of vector embeddings
            
        Returns:
            List of vector IDs
        """
        pass

    @abstractmethod
    async def search(
        self, query_embedding: List[float], top_k: int = 5, filter_dict: dict = None
    ) -> List[SearchResult]:
        """Search for similar vectors.
        
        Args:
            query_embedding: Query vector
            top_k: Number of results to return
            filter_dict: Optional metadata filters
            
        Returns:
            List of search results
        """
        pass

    @abstractmethod
    async def delete_by_document_id(self, document_id: UUID) -> bool:
        """Delete all vectors for a document.
        
        Args:
            document_id: Document identifier
            
        Returns:
            True if deleted successfully
        """
        pass

    @abstractmethod
    async def delete_by_ids(self, vector_ids: List[str]) -> bool:
        """Delete vectors by their IDs.
        
        Args:
            vector_ids: List of vector IDs to delete
            
        Returns:
            True if deleted successfully
        """
        pass

    @abstractmethod
    async def get_stats(self) -> dict:
        """Get vector store statistics.
        
        Returns:
            Dictionary with store statistics
        """
        pass
