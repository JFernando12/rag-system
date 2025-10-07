"""LLM service interface."""
from abc import ABC, abstractmethod
from typing import AsyncIterator, List, Optional

from ..entities import Message


class ILLMService(ABC):
    """Interface for Large Language Model service."""

    @abstractmethod
    async def generate(
        self,
        messages: List[Message],
        temperature: float = 0.7,
        max_tokens: int = 1000,
        **kwargs: any,
    ) -> str:
        """Generate a response from the LLM.
        
        Args:
            messages: Conversation history
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate
            **kwargs: Additional model parameters
            
        Returns:
            Generated response text
        """
        pass

    @abstractmethod
    async def generate_stream(
        self,
        messages: List[Message],
        temperature: float = 0.7,
        max_tokens: int = 1000,
        **kwargs: any,
    ) -> AsyncIterator[str]:
        """Generate a streaming response from the LLM.
        
        Args:
            messages: Conversation history
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate
            **kwargs: Additional model parameters
            
        Yields:
            Response chunks as they are generated
        """
        pass

    @abstractmethod
    async def generate_with_context(
        self,
        query: str,
        context: str,
        conversation_history: Optional[List[Message]] = None,
        temperature: float = 0.7,
        max_tokens: int = 1000,
    ) -> str:
        """Generate response with retrieved context.
        
        Args:
            query: User query
            context: Retrieved context from vector store
            conversation_history: Previous messages
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate
            
        Returns:
            Generated response
        """
        pass
