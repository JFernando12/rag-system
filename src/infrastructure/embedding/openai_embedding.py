"""OpenAI embedding service implementation."""
import logging
from typing import List

from openai import AsyncOpenAI

from ...core.config import get_settings
from ...domain.services import IEmbeddingService
from ...domain.value_objects import Embedding

logger = logging.getLogger(__name__)
settings = get_settings()


class OpenAIEmbeddingService(IEmbeddingService):
    """OpenAI implementation of embedding service."""

    def __init__(self) -> None:
        """Initialize OpenAI client."""
        self.client = AsyncOpenAI(api_key=settings.openai_api_key)
        self.model = settings.openai_embedding_model
        self.dimensions = settings.embedding_dimensions

    async def embed_text(self, text: str) -> Embedding:
        """Generate embedding for a single text."""
        response = await self.client.embeddings.create(
            input=text,
            model=self.model,
        )
        
        vector = response.data[0].embedding
        
        logger.debug(f"Generated embedding for text of length {len(text)}")
        
        return Embedding(
            vector=vector,
            model=self.model,
            dimensions=len(vector),
        )

    async def embed_texts(self, texts: List[str]) -> List[Embedding]:
        """Generate embeddings for multiple texts."""
        response = await self.client.embeddings.create(
            input=texts,
            model=self.model,
        )
        
        embeddings = []
        for data in response.data:
            embeddings.append(
                Embedding(
                    vector=data.embedding,
                    model=self.model,
                    dimensions=len(data.embedding),
                )
            )
        
        logger.info(f"Generated {len(embeddings)} embeddings")
        return embeddings

    def get_dimensions(self) -> int:
        """Get the embedding dimensions."""
        return self.dimensions
