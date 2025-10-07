"""Embedding value object."""
from dataclasses import dataclass
from typing import List


@dataclass(frozen=True)
class Embedding:
    """Represents a vector embedding."""
    
    vector: List[float]
    model: str
    dimensions: int
    
    def __post_init__(self) -> None:
        """Validate embedding."""
        if not self.vector:
            raise ValueError("Embedding vector cannot be empty")
        if len(self.vector) != self.dimensions:
            raise ValueError(f"Vector length {len(self.vector)} does not match dimensions {self.dimensions}")
