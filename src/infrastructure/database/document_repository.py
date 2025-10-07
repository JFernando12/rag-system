"""PostgreSQL implementation of Document repository."""
from typing import List, Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ...domain.entities import Document
from ...domain.repositories import IDocumentRepository
from .models import DocumentModel


class PostgresDocumentRepository(IDocumentRepository):
    """PostgreSQL implementation of document repository."""

    def __init__(self, session: AsyncSession) -> None:
        """Initialize repository with database session.
        
        Args:
            session: SQLAlchemy async session
        """
        self.session = session

    async def create(self, document: Document) -> Document:
        """Create a new document."""
        db_document = DocumentModel(
            id=document.id,
            content=document.content,
            source=document.source,
            metadata=document.metadata,
            embedding_id=document.embedding_id,
        )
        self.session.add(db_document)
        await self.session.commit()
        await self.session.refresh(db_document)
        return self._to_entity(db_document)

    async def get_by_id(self, document_id: UUID) -> Optional[Document]:
        """Get document by ID."""
        stmt = select(DocumentModel).where(DocumentModel.id == document_id)
        result = await self.session.execute(stmt)
        db_document = result.scalar_one_or_none()
        return self._to_entity(db_document) if db_document else None

    async def get_all(self, skip: int = 0, limit: int = 100) -> List[Document]:
        """Get all documents with pagination."""
        stmt = select(DocumentModel).offset(skip).limit(limit)
        result = await self.session.execute(stmt)
        db_documents = result.scalars().all()
        return [self._to_entity(doc) for doc in db_documents]

    async def update(self, document: Document) -> Document:
        """Update an existing document."""
        stmt = select(DocumentModel).where(DocumentModel.id == document.id)
        result = await self.session.execute(stmt)
        db_document = result.scalar_one_or_none()
        
        if not db_document:
            raise ValueError(f"Document {document.id} not found")
        
        db_document.content = document.content
        db_document.metadata = document.metadata
        db_document.embedding_id = document.embedding_id
        
        await self.session.commit()
        await self.session.refresh(db_document)
        return self._to_entity(db_document)

    async def delete(self, document_id: UUID) -> bool:
        """Delete a document."""
        stmt = select(DocumentModel).where(DocumentModel.id == document_id)
        result = await self.session.execute(stmt)
        db_document = result.scalar_one_or_none()
        
        if not db_document:
            return False
        
        await self.session.delete(db_document)
        await self.session.commit()
        return True

    async def find_by_source(self, source: str) -> Optional[Document]:
        """Find document by source."""
        stmt = select(DocumentModel).where(DocumentModel.source == source)
        result = await self.session.execute(stmt)
        db_document = result.scalar_one_or_none()
        return self._to_entity(db_document) if db_document else None

    @staticmethod
    def _to_entity(db_document: DocumentModel) -> Document:
        """Convert database model to domain entity."""
        return Document(
            id=db_document.id,
            content=db_document.content,
            source=db_document.source,
            metadata=db_document.metadata,
            embedding_id=db_document.embedding_id,
            created_at=db_document.created_at,
            updated_at=db_document.updated_at,
        )
