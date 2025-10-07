"""Query value object."""
from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class Query:
    """Represents a user query with search parameters."""
    
    text: str
    top_k: int = 5
    temperature: float = 0.7
    max_tokens: int = 1000
    conversation_id: Optional[str] = None
    
    def __post_init__(self) -> None:
        """Validate query parameters."""
        if not self.text or not self.text.strip():
            raise ValueError("Query text cannot be empty")
        if self.top_k < 1:
            raise ValueError("top_k must be at least 1")
        if not 0 <= self.temperature <= 2:
            raise ValueError("temperature must be between 0 and 2")
        if self.max_tokens < 1:
            raise ValueError("max_tokens must be at least 1")
