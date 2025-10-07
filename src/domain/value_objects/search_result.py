"""Search result value object."""
from dataclasses import dataclass
from typing import Dict, Optional
from uuid import UUID


@dataclass(frozen=True)
class SearchResult:
    """Represents a search result from vector store."""
    
    chunk_id: UUID
    document_id: UUID
    content: str
    score: float
    metadata: Dict[str, any]
    source: Optional[str] = None
    
    def __post_init__(self) -> None:
        """Validate search result."""
        if self.score < 0 or self.score > 1:
            raise ValueError("Score must be between 0 and 1")
