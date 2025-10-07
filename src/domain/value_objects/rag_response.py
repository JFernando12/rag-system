"""RAG response value object."""
from dataclasses import dataclass
from typing import List, Optional

from .search_result import SearchResult


@dataclass(frozen=True)
class RAGResponse:
    """Represents a complete RAG system response."""
    
    answer: str
    sources: List[SearchResult]
    conversation_id: Optional[str] = None
    metadata: Optional[dict] = None
    
    def __post_init__(self) -> None:
        """Validate response."""
        if not self.answer:
            raise ValueError("Answer cannot be empty")
