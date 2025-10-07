"""Document ingestion use case."""
import logging
from typing import List

from ...domain.entities import Chunk, Document
from ...domain.repositories import IChunkRepository, IDocumentRepository, IVectorStoreRepository
from ...domain.services import IEmbeddingService, ITextSplitterService

logger = logging.getLogger(__name__)


class IngestDocumentUseCase:
    """Use case for ingesting documents into the RAG system."""

    def __init__(
        self,
        document_repo: IDocumentRepository,
        chunk_repo: IChunkRepository,
        vector_store: IVectorStoreRepository,
        text_splitter: ITextSplitterService,
        embedding_service: IEmbeddingService,
    ) -> None:
        """Initialize use case with dependencies.
        
        Args:
            document_repo: Document repository
            chunk_repo: Chunk repository
            vector_store: Vector store repository
            text_splitter: Text splitting service
            embedding_service: Embedding generation service
        """
        self.document_repo = document_repo
        self.chunk_repo = chunk_repo
        self.vector_store = vector_store
        self.text_splitter = text_splitter
        self.embedding_service = embedding_service

    async def execute(self, content: str, source: str, metadata: dict = None) -> Document:
        """Ingest a document.
        
        Args:
            content: Document content
            source: Document source
            metadata: Additional metadata
            
        Returns:
            Created document
            
        Raises:
            ValueError: If document with same source already exists
        """
        logger.info(f"Ingesting document from source: {source}")
        
        # Check if document already exists
        existing = await self.document_repo.find_by_source(source)
        if existing:
            raise ValueError(f"Document with source {source} already exists")
        
        # Create document entity
        document = Document(
            content=content,
            source=source,
            metadata=metadata or {},
        )
        
        # Save document to database
        document = await self.document_repo.create(document)
        logger.info(f"Created document {document.id}")
        
        # Split document into chunks
        chunks = self.text_splitter.split_document(document)
        logger.info(f"Split document into {len(chunks)} chunks")
        
        # Generate embeddings for chunks
        chunk_texts = [chunk.content for chunk in chunks]
        embeddings = await self.embedding_service.embed_texts(chunk_texts)
        logger.info(f"Generated {len(embeddings)} embeddings")
        
        # Store chunks in database
        chunks = await self.chunk_repo.create_many(chunks)
        
        # Store embeddings in vector store
        embedding_vectors = [emb.vector for emb in embeddings]
        vector_ids = await self.vector_store.upsert_chunks(chunks, embedding_vectors)
        
        logger.info(f"Successfully ingested document {document.id} with {len(chunks)} chunks")
        
        return document
