"""Chunk entity representing a document chunk."""
from datetime import datetime
from typing import Dict, List, Optional
from uuid import UUID

from .base import Entity


class Chunk(Entity):
    """Represents a chunk of a document for vector storage."""

    def __init__(
        self,
        document_id: UUID,
        content: str,
        chunk_index: int,
        metadata: Optional[Dict[str, any]] = None,
        id: Optional[UUID] = None,
        vector_id: Optional[str] = None,
        embedding: Optional[List[float]] = None,
    ) -> None:
        """Initialize a document chunk.
        
        Args:
            document_id: ID of the parent document
            content: The text content of this chunk
            chunk_index: Position of this chunk in the document
            metadata: Additional metadata
            id: Unique identifier
            vector_id: ID in the vector store
            embedding: Vector embedding of the chunk
        """
        super().__init__(id)
        self._document_id = document_id
        self._content = content
        self._chunk_index = chunk_index
        self._metadata = metadata or {}
        self._vector_id = vector_id
        self._embedding = embedding

    @property
    def document_id(self) -> UUID:
        """Get parent document ID."""
        return self._document_id

    @property
    def content(self) -> str:
        """Get chunk content."""
        return self._content

    @property
    def chunk_index(self) -> int:
        """Get chunk index."""
        return self._chunk_index

    @property
    def metadata(self) -> Dict[str, any]:
        """Get chunk metadata."""
        return self._metadata.copy()

    @property
    def vector_id(self) -> Optional[str]:
        """Get vector store ID."""
        return self._vector_id

    @property
    def embedding(self) -> Optional[List[float]]:
        """Get embedding vector."""
        return self._embedding.copy() if self._embedding else None

    def set_embedding(self, embedding: List[float], vector_id: str) -> None:
        """Set the embedding vector and vector store ID.
        
        Args:
            embedding: The vector embedding
            vector_id: ID in the vector store
        """
        self._embedding = embedding
        self._vector_id = vector_id
        self._updated_at = datetime.utcnow()

    def __repr__(self) -> str:
        """String representation."""
        return f"Chunk(id={self.id}, document_id={self.document_id}, index={self.chunk_index})"
