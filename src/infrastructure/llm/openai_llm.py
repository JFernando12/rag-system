"""OpenAI LLM service implementation."""
import logging
from typing import AsyncIterator, List, Optional

from openai import AsyncOpenAI

from ...core.config import get_settings
from ...domain.entities import Message, MessageRole
from ...domain.services import ILLMService

logger = logging.getLogger(__name__)
settings = get_settings()


class OpenAILLMService(ILLMService):
    """OpenAI implementation of LLM service."""

    def __init__(self) -> None:
        """Initialize OpenAI client."""
        self.client = AsyncOpenAI(api_key=settings.openai_api_key)
        self.model = settings.openai_model

    async def generate(
        self,
        messages: List[Message],
        temperature: float = 0.7,
        max_tokens: int = 1000,
        **kwargs: any,
    ) -> str:
        """Generate a response from the LLM."""
        formatted_messages = [msg.to_dict() for msg in messages]
        
        response = await self.client.chat.completions.create(
            model=self.model,
            messages=formatted_messages,
            temperature=temperature,
            max_tokens=max_tokens,
            **kwargs,
        )
        
        content = response.choices[0].message.content
        logger.info(f"Generated response with {response.usage.total_tokens} tokens")
        
        return content

    async def generate_stream(
        self,
        messages: List[Message],
        temperature: float = 0.7,
        max_tokens: int = 1000,
        **kwargs: any,
    ) -> AsyncIterator[str]:
        """Generate a streaming response from the LLM."""
        formatted_messages = [msg.to_dict() for msg in messages]
        
        stream = await self.client.chat.completions.create(
            model=self.model,
            messages=formatted_messages,
            temperature=temperature,
            max_tokens=max_tokens,
            stream=True,
            **kwargs,
        )
        
        async for chunk in stream:
            if chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content

    async def generate_with_context(
        self,
        query: str,
        context: str,
        conversation_history: Optional[List[Message]] = None,
        temperature: float = 0.7,
        max_tokens: int = 1000,
    ) -> str:
        """Generate response with retrieved context."""
        # Build messages with system prompt and context
        messages = []
        
        # System message with instructions
        system_message = Message(
            conversation_id=None,
            role=MessageRole.SYSTEM,
            content=(
                "You are a helpful AI assistant. Use the following context to answer "
                "the user's question. If you cannot answer based on the context, say so. "
                "Always cite your sources when possible.\n\n"
                f"Context:\n{context}"
            ),
        )
        messages.append(system_message)
        
        # Add conversation history if provided
        if conversation_history:
            messages.extend(conversation_history)
        
        # Add current query
        user_message = Message(
            conversation_id=None,
            role=MessageRole.USER,
            content=query,
        )
        messages.append(user_message)
        
        return await self.generate(
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
        )
