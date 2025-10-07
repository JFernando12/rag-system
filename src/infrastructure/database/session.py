"""Database session and connection management."""
from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from ...core.config import get_settings

settings = get_settings()


class DatabaseSession:
    """Database session manager."""

    def __init__(self) -> None:
        """Initialize database engine and session maker."""
        self.engine = create_async_engine(
            settings.database_url,
            echo=settings.debug,
            poolclass=NullPool if settings.debug else None,
            pool_pre_ping=True,
        )
        self.async_session = async_sessionmaker(
            self.engine,
            class_=AsyncSession,
            expire_on_commit=False,
            autocommit=False,
            autoflush=False,
        )

    async def get_session(self) -> AsyncGenerator[AsyncSession, None]:
        """Get database session.
        
        Yields:
            AsyncSession instance
        """
        async with self.async_session() as session:
            try:
                yield session
            except Exception:
                await session.rollback()
                raise
            finally:
                await session.close()

    async def close(self) -> None:
        """Close database connection."""
        await self.engine.dispose()


# Global database session instance
db_session = DatabaseSession()


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Dependency for getting database session.
    
    Yields:
        AsyncSession instance
    """
    async for session in db_session.get_session():
        yield session
