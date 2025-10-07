"""Text splitter service interface."""
from abc import ABC, abstractmethod
from typing import List

from ..entities import Chunk, Document


class ITextSplitterService(ABC):
    """Interface for text splitting service."""

    @abstractmethod
    def split_document(self, document: Document) -> List[Chunk]:
        """Split a document into chunks.
        
        Args:
            document: Document to split
            
        Returns:
            List of chunks
        """
        pass

    @abstractmethod
    def split_text(self, text: str, metadata: dict = None) -> List[str]:
        """Split text into chunks.
        
        Args:
            text: Text to split
            metadata: Optional metadata
            
        Returns:
            List of text chunks
        """
        pass
