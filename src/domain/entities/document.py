"""Document entity representing a document in the system."""
from datetime import datetime
from typing import Dict, List, Optional
from uuid import UUID

from .base import Entity


class Document(Entity):
    """Represents a document with its content and metadata."""

    def __init__(
        self,
        content: str,
        source: str,
        metadata: Optional[Dict[str, any]] = None,
        id: Optional[UUID] = None,
        embedding_id: Optional[str] = None,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None,
    ) -> None:
        """Initialize a document.
        
        Args:
            content: The textual content of the document
            source: Source of the document (file path, URL, etc.)
            metadata: Additional metadata about the document
            id: Unique identifier
            embedding_id: Reference to the vector embedding in Pinecone
            created_at: Creation timestamp
            updated_at: Last update timestamp
        """
        super().__init__(id)
        self._content = content
        self._source = source
        self._metadata = metadata or {}
        self._embedding_id = embedding_id
        
        if created_at:
            self._created_at = created_at
        if updated_at:
            self._updated_at = updated_at

    @property
    def content(self) -> str:
        """Get document content."""
        return self._content

    @property
    def source(self) -> str:
        """Get document source."""
        return self._source

    @property
    def metadata(self) -> Dict[str, any]:
        """Get document metadata."""
        return self._metadata.copy()

    @property
    def embedding_id(self) -> Optional[str]:
        """Get embedding ID reference."""
        return self._embedding_id

    def set_embedding_id(self, embedding_id: str) -> None:
        """Set the embedding ID after vectorization.
        
        Args:
            embedding_id: The ID of the vector in Pinecone
        """
        self._embedding_id = embedding_id
        self._updated_at = datetime.utcnow()

    def update_metadata(self, metadata: Dict[str, any]) -> None:
        """Update document metadata.
        
        Args:
            metadata: New metadata to merge with existing
        """
        self._metadata.update(metadata)
        self._updated_at = datetime.utcnow()

    def __repr__(self) -> str:
        """String representation."""
        return f"Document(id={self.id}, source={self.source})"
