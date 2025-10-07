"""PostgreSQL implementation of Chunk repository."""
from typing import List, Optional
from uuid import UUID

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from ...domain.entities import Chunk
from ...domain.repositories import IChunkRepository
from .models import ChunkModel


class PostgresChunkRepository(IChunkRepository):
    """PostgreSQL implementation of chunk repository."""

    def __init__(self, session: AsyncSession) -> None:
        """Initialize repository with database session.
        
        Args:
            session: SQLAlchemy async session
        """
        self.session = session

    async def create(self, chunk: Chunk) -> Chunk:
        """Create a new chunk."""
        db_chunk = ChunkModel(
            id=chunk.id,
            document_id=chunk.document_id,
            content=chunk.content,
            chunk_index=chunk.chunk_index,
            metadata=chunk.metadata,
            vector_id=chunk.vector_id,
        )
        self.session.add(db_chunk)
        await self.session.commit()
        await self.session.refresh(db_chunk)
        return self._to_entity(db_chunk)

    async def create_many(self, chunks: List[Chunk]) -> List[Chunk]:
        """Create multiple chunks in batch."""
        db_chunks = [
            ChunkModel(
                id=chunk.id,
                document_id=chunk.document_id,
                content=chunk.content,
                chunk_index=chunk.chunk_index,
                metadata=chunk.metadata,
                vector_id=chunk.vector_id,
            )
            for chunk in chunks
        ]
        self.session.add_all(db_chunks)
        await self.session.commit()
        
        # Refresh all chunks
        for db_chunk in db_chunks:
            await self.session.refresh(db_chunk)
        
        return [self._to_entity(db_chunk) for db_chunk in db_chunks]

    async def get_by_id(self, chunk_id: UUID) -> Optional[Chunk]:
        """Get chunk by ID."""
        stmt = select(ChunkModel).where(ChunkModel.id == chunk_id)
        result = await self.session.execute(stmt)
        db_chunk = result.scalar_one_or_none()
        return self._to_entity(db_chunk) if db_chunk else None

    async def get_by_document_id(self, document_id: UUID) -> List[Chunk]:
        """Get all chunks for a document."""
        stmt = (
            select(ChunkModel)
            .where(ChunkModel.document_id == document_id)
            .order_by(ChunkModel.chunk_index)
        )
        result = await self.session.execute(stmt)
        db_chunks = result.scalars().all()
        return [self._to_entity(chunk) for chunk in db_chunks]

    async def delete_by_document_id(self, document_id: UUID) -> int:
        """Delete all chunks for a document."""
        stmt = delete(ChunkModel).where(ChunkModel.document_id == document_id)
        result = await self.session.execute(stmt)
        await self.session.commit()
        return result.rowcount

    @staticmethod
    def _to_entity(db_chunk: ChunkModel) -> Chunk:
        """Convert database model to domain entity."""
        return Chunk(
            id=db_chunk.id,
            document_id=db_chunk.document_id,
            content=db_chunk.content,
            chunk_index=db_chunk.chunk_index,
            metadata=db_chunk.metadata,
            vector_id=db_chunk.vector_id,
        )
