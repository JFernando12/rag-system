"""Pinecone vector store implementation."""
import logging
from typing import List
from uuid import UUID

from pinecone import Pinecone, ServerlessSpec

from ...core.config import get_settings
from ...domain.entities import Chunk
from ...domain.repositories import IVectorStoreRepository
from ...domain.value_objects import SearchResult

logger = logging.getLogger(__name__)
settings = get_settings()


class PineconeVectorStore(IVectorStoreRepository):
    """Pinecone implementation of vector store repository."""

    def __init__(self) -> None:
        """Initialize Pinecone client and index."""
        self.pc = Pinecone(api_key=settings.pinecone_api_key)
        self.index_name = settings.pinecone_index_name
        
        # Create index if it doesn't exist
        if self.index_name not in self.pc.list_indexes().names():
            self.pc.create_index(
                name=self.index_name,
                dimension=settings.embedding_dimensions,
                metric="cosine",
                spec=ServerlessSpec(
                    cloud="aws",
                    region=settings.pinecone_environment
                )
            )
        
        self.index = self.pc.Index(self.index_name)

    async def upsert_chunk(self, chunk: Chunk, embedding: List[float]) -> str:
        """Insert or update a chunk with its embedding."""
        vector_id = str(chunk.id)
        
        metadata = {
            "chunk_id": str(chunk.id),
            "document_id": str(chunk.document_id),
            "content": chunk.content,
            "chunk_index": chunk.chunk_index,
            **chunk.metadata,
        }
        
        self.index.upsert(
            vectors=[(vector_id, embedding, metadata)],
            namespace="default"
        )
        
        logger.info(f"Upserted chunk {chunk.id} to Pinecone")
        return vector_id

    async def upsert_chunks(
        self, chunks: List[Chunk], embeddings: List[List[float]]
    ) -> List[str]:
        """Insert or update multiple chunks with embeddings."""
        if len(chunks) != len(embeddings):
            raise ValueError("Number of chunks and embeddings must match")
        
        vectors = []
        for chunk, embedding in zip(chunks, embeddings):
            vector_id = str(chunk.id)
            metadata = {
                "chunk_id": str(chunk.id),
                "document_id": str(chunk.document_id),
                "content": chunk.content,
                "chunk_index": chunk.chunk_index,
                **chunk.metadata,
            }
            vectors.append((vector_id, embedding, metadata))
        
        # Batch upsert
        self.index.upsert(vectors=vectors, namespace="default")
        
        logger.info(f"Upserted {len(chunks)} chunks to Pinecone")
        return [str(chunk.id) for chunk in chunks]

    async def search(
        self, query_embedding: List[float], top_k: int = 5, filter_dict: dict = None
    ) -> List[SearchResult]:
        """Search for similar vectors."""
        response = self.index.query(
            vector=query_embedding,
            top_k=top_k,
            include_metadata=True,
            namespace="default",
            filter=filter_dict,
        )
        
        results = []
        for match in response.matches:
            metadata = match.metadata
            results.append(
                SearchResult(
                    chunk_id=UUID(metadata["chunk_id"]),
                    document_id=UUID(metadata["document_id"]),
                    content=metadata["content"],
                    score=float(match.score),
                    metadata=metadata,
                    source=metadata.get("source"),
                )
            )
        
        logger.info(f"Found {len(results)} similar chunks")
        return results

    async def delete_by_document_id(self, document_id: UUID) -> bool:
        """Delete all vectors for a document."""
        try:
            self.index.delete(
                filter={"document_id": str(document_id)},
                namespace="default"
            )
            logger.info(f"Deleted vectors for document {document_id}")
            return True
        except Exception as e:
            logger.error(f"Error deleting vectors for document {document_id}: {e}")
            return False

    async def delete_by_ids(self, vector_ids: List[str]) -> bool:
        """Delete vectors by their IDs."""
        try:
            self.index.delete(ids=vector_ids, namespace="default")
            logger.info(f"Deleted {len(vector_ids)} vectors")
            return True
        except Exception as e:
            logger.error(f"Error deleting vectors: {e}")
            return False

    async def get_stats(self) -> dict:
        """Get vector store statistics."""
        stats = self.index.describe_index_stats()
        return {
            "total_vectors": stats.total_vector_count,
            "dimension": stats.dimension,
            "index_fullness": stats.index_fullness,
        }
