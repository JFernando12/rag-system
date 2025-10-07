"""Domain service interfaces."""
from abc import ABC, abstractmethod
from typing import List

from ..value_objects import Embedding


class IEmbeddingService(ABC):
    """Interface for embedding generation service."""

    @abstractmethod
    async def embed_text(self, text: str) -> Embedding:
        """Generate embedding for a single text.
        
        Args:
            text: Text to embed
            
        Returns:
            Embedding value object
        """
        pass

    @abstractmethod
    async def embed_texts(self, texts: List[str]) -> List[Embedding]:
        """Generate embeddings for multiple texts.
        
        Args:
            texts: List of texts to embed
            
        Returns:
            List of embeddings
        """
        pass

    @abstractmethod
    def get_dimensions(self) -> int:
        """Get the embedding dimensions.
        
        Returns:
            Number of dimensions
        """
        pass
