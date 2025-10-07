"""Chunk repository interface."""
from abc import ABC, abstractmethod
from typing import List, Optional
from uuid import UUID

from ..entities import Chunk


class IChunkRepository(ABC):
    """Interface for chunk repository operations."""

    @abstractmethod
    async def create(self, chunk: Chunk) -> Chunk:
        """Create a new chunk.
        
        Args:
            chunk: Chunk to create
            
        Returns:
            Created chunk with ID
        """
        pass

    @abstractmethod
    async def create_many(self, chunks: List[Chunk]) -> List[Chunk]:
        """Create multiple chunks in batch.
        
        Args:
            chunks: List of chunks to create
            
        Returns:
            List of created chunks
        """
        pass

    @abstractmethod
    async def get_by_id(self, chunk_id: UUID) -> Optional[Chunk]:
        """Get chunk by ID.
        
        Args:
            chunk_id: Chunk identifier
            
        Returns:
            Chunk if found, None otherwise
        """
        pass

    @abstractmethod
    async def get_by_document_id(self, document_id: UUID) -> List[Chunk]:
        """Get all chunks for a document.
        
        Args:
            document_id: Document identifier
            
        Returns:
            List of chunks
        """
        pass

    @abstractmethod
    async def delete_by_document_id(self, document_id: UUID) -> int:
        """Delete all chunks for a document.
        
        Args:
            document_id: Document identifier
            
        Returns:
            Number of chunks deleted
        """
        pass
