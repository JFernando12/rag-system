"""Query RAG system use case."""
import logging
from typing import List, Optional
from uuid import UUID

from ...domain.entities import Conversation, Message, MessageRole
from ...domain.repositories import IConversationRepository, IVectorStoreRepository
from ...domain.services import IEmbeddingService, ILLMService
from ...domain.value_objects import RAGResponse, Query, SearchResult

logger = logging.getLogger(__name__)


class QueryRAGUseCase:
    """Use case for querying the RAG system."""

    def __init__(
        self,
        vector_store: IVectorStoreRepository,
        embedding_service: IEmbeddingService,
        llm_service: ILLMService,
        conversation_repo: IConversationRepository,
    ) -> None:
        """Initialize use case with dependencies.
        
        Args:
            vector_store: Vector store repository
            embedding_service: Embedding generation service
            llm_service: LLM service
            conversation_repo: Conversation repository
        """
        self.vector_store = vector_store
        self.embedding_service = embedding_service
        self.llm_service = llm_service
        self.conversation_repo = conversation_repo

    async def execute(
        self,
        query: Query,
    ) -> RAGResponse:
        """Execute RAG query.
        
        Args:
            query: Query value object
            
        Returns:
            RAG response with answer and sources
        """
        logger.info(f"Processing query: {query.text[:100]}...")
        
        # Get conversation history if conversation_id provided
        conversation_history: List[Message] = []
        conversation: Optional[Conversation] = None
        
        if query.conversation_id:
            try:
                conversation_id = UUID(query.conversation_id)
                conversation = await self.conversation_repo.get_by_id(conversation_id)
                if conversation:
                    conversation_history = conversation.get_context(max_messages=10)
            except ValueError:
                logger.warning(f"Invalid conversation ID: {query.conversation_id}")
        
        # Generate query embedding
        query_embedding = await self.embedding_service.embed_text(query.text)
        logger.info("Generated query embedding")
        
        # Search vector store
        search_results = await self.vector_store.search(
            query_embedding=query_embedding.vector,
            top_k=query.top_k,
        )
        logger.info(f"Found {len(search_results)} relevant chunks")
        
        # Build context from search results
        context = self._build_context(search_results)
        
        # Generate response using LLM
        answer = await self.llm_service.generate_with_context(
            query=query.text,
            context=context,
            conversation_history=conversation_history,
            temperature=query.temperature,
            max_tokens=query.max_tokens,
        )
        logger.info("Generated LLM response")
        
        # Create or update conversation
        if conversation:
            # Add user message
            user_message = Message(
                conversation_id=conversation.id,
                role=MessageRole.USER,
                content=query.text,
            )
            await self.conversation_repo.add_message(conversation.id, user_message)
            
            # Add assistant message
            assistant_message = Message(
                conversation_id=conversation.id,
                role=MessageRole.ASSISTANT,
                content=answer,
                sources=[str(result.document_id) for result in search_results],
            )
            await self.conversation_repo.add_message(conversation.id, assistant_message)
        
        # Build response
        response = RAGResponse(
            answer=answer,
            sources=search_results,
            conversation_id=query.conversation_id,
            metadata={
                "num_sources": len(search_results),
                "temperature": query.temperature,
            },
        )
        
        return response

    def _build_context(self, search_results: List[SearchResult]) -> str:
        """Build context string from search results.
        
        Args:
            search_results: List of search results
            
        Returns:
            Formatted context string
        """
        context_parts = []
        for idx, result in enumerate(search_results, 1):
            source_info = f" (Source: {result.source})" if result.source else ""
            context_parts.append(
                f"[{idx}]{source_info}\n{result.content}\n"
            )
        
        return "\n---\n".join(context_parts)
