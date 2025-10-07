"""Repository interfaces following the Repository pattern."""
from abc import ABC, abstractmethod
from typing import List, Optional
from uuid import UUID

from ..entities import Document


class IDocumentRepository(ABC):
    """Interface for document repository operations."""

    @abstractmethod
    async def create(self, document: Document) -> Document:
        """Create a new document.
        
        Args:
            document: Document to create
            
        Returns:
            Created document with ID
        """
        pass

    @abstractmethod
    async def get_by_id(self, document_id: UUID) -> Optional[Document]:
        """Get document by ID.
        
        Args:
            document_id: Document identifier
            
        Returns:
            Document if found, None otherwise
        """
        pass

    @abstractmethod
    async def get_all(self, skip: int = 0, limit: int = 100) -> List[Document]:
        """Get all documents with pagination.
        
        Args:
            skip: Number of documents to skip
            limit: Maximum number of documents to return
            
        Returns:
            List of documents
        """
        pass

    @abstractmethod
    async def update(self, document: Document) -> Document:
        """Update an existing document.
        
        Args:
            document: Document with updated data
            
        Returns:
            Updated document
        """
        pass

    @abstractmethod
    async def delete(self, document_id: UUID) -> bool:
        """Delete a document.
        
        Args:
            document_id: Document identifier
            
        Returns:
            True if deleted, False if not found
        """
        pass

    @abstractmethod
    async def find_by_source(self, source: str) -> Optional[Document]:
        """Find document by source.
        
        Args:
            source: Document source
            
        Returns:
            Document if found, None otherwise
        """
        pass
