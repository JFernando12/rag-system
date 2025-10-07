"""Delete document use case."""
import logging
from uuid import UUID

from ...domain.repositories import IChunkRepository, IDocumentRepository, IVectorStoreRepository

logger = logging.getLogger(__name__)


class DeleteDocumentUseCase:
    """Use case for deleting documents from the RAG system."""

    def __init__(
        self,
        document_repo: IDocumentRepository,
        chunk_repo: IChunkRepository,
        vector_store: IVectorStoreRepository,
    ) -> None:
        """Initialize use case with dependencies.
        
        Args:
            document_repo: Document repository
            chunk_repo: Chunk repository
            vector_store: Vector store repository
        """
        self.document_repo = document_repo
        self.chunk_repo = chunk_repo
        self.vector_store = vector_store

    async def execute(self, document_id: UUID) -> bool:
        """Delete a document and its chunks.
        
        Args:
            document_id: Document identifier
            
        Returns:
            True if deleted successfully
            
        Raises:
            ValueError: If document not found
        """
        logger.info(f"Deleting document {document_id}")
        
        # Check if document exists
        document = await self.document_repo.get_by_id(document_id)
        if not document:
            raise ValueError(f"Document {document_id} not found")
        
        # Delete from vector store
        await self.vector_store.delete_by_document_id(document_id)
        logger.info(f"Deleted vectors for document {document_id}")
        
        # Delete chunks from database
        chunk_count = await self.chunk_repo.delete_by_document_id(document_id)
        logger.info(f"Deleted {chunk_count} chunks for document {document_id}")
        
        # Delete document from database
        deleted = await self.document_repo.delete(document_id)
        
        if deleted:
            logger.info(f"Successfully deleted document {document_id}")
        
        return deleted
