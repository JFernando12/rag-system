"""
Advanced LangGraph workflow for multi-turn conversations.

This demonstrates LangGraph's key features:
- Conditional edges (routing based on state)
- Multi-node workflows with branching logic
- State persistence across turns
- Human-in-the-loop patterns
"""
import logging
from typing import TypedDict, List, Literal, Optional

from langgraph.graph import StateGraph, END
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage

from ..domain.entities import Message, MessageRole, Conversation
from ..domain.interfaces import (
    IEmbeddingService,
    ILLMService,
    IVectorStoreRepository,
    IChunkRepository,
    IConversationRepository,
)
from ..domain.value_objects import SearchResult

logger = logging.getLogger(__name__)


class ConversationState(TypedDict):
    """State for conversation workflow."""
    conversation_id: str
    query: str
    conversation_history: List[Message]
    search_results: Optional[List[SearchResult]]
    needs_retrieval: bool
    answer: str
    confidence_score: float
    metadata: dict


class ConversationWorkflow:
    """
    Advanced LangGraph workflow for conversational RAG.
    
    This workflow demonstrates:
    1. Conditional routing - decides if retrieval is needed
    2. Conversation context management
    3. Confidence-based fallback logic
    4. Multi-turn state tracking
    """
    
    def __init__(
        self,
        embedding_service: IEmbeddingService,
        llm_service: ILLMService,
        vector_store: IVectorStoreRepository,
        chunk_repository: IChunkRepository,
        conversation_repository: IConversationRepository,
    ):
        self.embedding_service = embedding_service
        self.llm_service = llm_service
        self.vector_store = vector_store
        self.chunk_repository = chunk_repository
        self.conversation_repository = conversation_repository
        self.graph = self._build_graph()
    
    def _build_graph(self) -> StateGraph:
        """
        Build the LangGraph state graph with conditional logic.
        
        Flow:
        1. classify_query → decides if we need retrieval
        2a. If needs retrieval → retrieve → generate_with_context
        2b. If conversational → generate_conversational
        3. check_confidence → verify answer quality
        4a. If confident → END
        4b. If uncertain → fallback_response → END
        """
        workflow = StateGraph(ConversationState)
        
        # Add nodes
        workflow.add_node("classify_query", self._classify_query)
        workflow.add_node("retrieve", self._retrieve)
        workflow.add_node("generate_with_context", self._generate_with_context)
        workflow.add_node("generate_conversational", self._generate_conversational)
        workflow.add_node("check_confidence", self._check_confidence)
        workflow.add_node("fallback_response", self._fallback_response)
        
        # Set entry point
        workflow.set_entry_point("classify_query")
        
        # Add conditional edges
        workflow.add_conditional_edges(
            "classify_query",
            self._should_retrieve,
            {
                "retrieve": "retrieve",
                "conversational": "generate_conversational",
            },
        )
        
        # Linear edges
        workflow.add_edge("retrieve", "generate_with_context")
        workflow.add_edge("generate_with_context", "check_confidence")
        workflow.add_edge("generate_conversational", "check_confidence")
        
        # Confidence-based routing
        workflow.add_conditional_edges(
            "check_confidence",
            self._is_confident,
            {
                "confident": END,
                "uncertain": "fallback_response",
            },
        )
        
        workflow.add_edge("fallback_response", END)
        
        return workflow.compile()
    
    async def _classify_query(self, state: ConversationState) -> ConversationState:
        """
        Classify if the query needs retrieval or is purely conversational.
        
        Examples:
        - "What is the capital of France?" → conversational
        - "According to the document, what..." → needs retrieval
        - "Tell me more about that" → needs retrieval (context dependent)
        """
        logger.info("Classifying query type")
        
        # Simple heuristic: check for retrieval keywords
        retrieval_keywords = [
            "document", "according to", "in the", "based on",
            "from the", "what does", "explain", "describe",
        ]
        
        query_lower = state["query"].lower()
        needs_retrieval = any(keyword in query_lower for keyword in retrieval_keywords)
        
        # Also check if conversation history suggests retrieval context
        if not needs_retrieval and state["conversation_history"]:
            # If previous messages mentioned documents, continue retrieval mode
            recent_context = " ".join([
                msg.content for msg in state["conversation_history"][-3:]
            ])
            needs_retrieval = any(keyword in recent_context.lower() for keyword in retrieval_keywords)
        
        state["needs_retrieval"] = needs_retrieval
        state["metadata"]["classification"] = "retrieval" if needs_retrieval else "conversational"
        
        logger.info(f"Query classified as: {state['metadata']['classification']}")
        return state
    
    def _should_retrieve(self, state: ConversationState) -> Literal["retrieve", "conversational"]:
        """Router function for conditional edge."""
        return "retrieve" if state["needs_retrieval"] else "conversational"
    
    async def _retrieve(self, state: ConversationState) -> ConversationState:
        """Retrieve relevant context from vector store."""
        logger.info("Retrieving relevant documents")
        
        # Generate embedding
        embedding_result = await self.embedding_service.embed_text(state["query"])
        
        # Search vector store
        search_results = await self.vector_store.search(
            query_embedding=embedding_result.vector,
            top_k=5,
        )
        
        state["search_results"] = search_results
        state["metadata"]["num_results"] = len(search_results)
        
        return state
    
    async def _generate_with_context(self, state: ConversationState) -> ConversationState:
        """Generate answer using retrieved context."""
        logger.info("Generating answer with context")
        
        # Build context from search results
        context_parts = []
        for idx, result in enumerate(state["search_results"], 1):
            source_info = f" (Source: {result.source})" if result.source else ""
            context_parts.append(f"[{idx}]{source_info}\n{result.content}\n")
        context = "\n---\n".join(context_parts)
        
        # Build message history
        messages = []
        
        # System message with context
        system_content = (
            "You are a helpful AI assistant. Use the following context to answer "
            "the user's question. If you cannot answer based on the context, say so. "
            "Always cite your sources using the [number] format.\n\n"
            f"Context:\n{context}"
        )
        messages.append(Message(
            conversation_id=state["conversation_id"],
            role=MessageRole.SYSTEM,
            content=system_content,
        ))
        
        # Add conversation history
        messages.extend(state["conversation_history"][-5:])  # Last 5 messages
        
        # Add current query
        messages.append(Message(
            conversation_id=state["conversation_id"],
            role=MessageRole.USER,
            content=state["query"],
        ))
        
        # Generate response
        answer = await self.llm_service.generate(
            messages=messages,
            temperature=0.7,
        )
        
        state["answer"] = answer
        state["metadata"]["generation_type"] = "with_context"
        
        return state
    
    async def _generate_conversational(self, state: ConversationState) -> ConversationState:
        """Generate conversational answer without retrieval."""
        logger.info("Generating conversational answer")
        
        # Build message history
        messages = [
            Message(
                conversation_id=state["conversation_id"],
                role=MessageRole.SYSTEM,
                content="You are a helpful AI assistant. Answer the user's question naturally.",
            )
        ]
        
        messages.extend(state["conversation_history"][-5:])
        messages.append(Message(
            conversation_id=state["conversation_id"],
            role=MessageRole.USER,
            content=state["query"],
        ))
        
        answer = await self.llm_service.generate(
            messages=messages,
            temperature=0.8,
        )
        
        state["answer"] = answer
        state["metadata"]["generation_type"] = "conversational"
        
        return state
    
    async def _check_confidence(self, state: ConversationState) -> ConversationState:
        """
        Evaluate confidence in the generated answer.
        
        This could use various heuristics:
        - Answer length
        - Presence of uncertainty phrases
        - LLM confidence scores (if available)
        """
        answer = state["answer"].lower()
        
        # Simple heuristic: check for uncertainty phrases
        uncertain_phrases = [
            "i don't know", "i'm not sure", "i cannot",
            "unclear", "ambiguous", "insufficient information",
        ]
        
        is_uncertain = any(phrase in answer for phrase in uncertain_phrases)
        
        # Check answer length (very short might indicate uncertainty)
        is_too_short = len(answer.split()) < 10
        
        confidence = 0.3 if (is_uncertain or is_too_short) else 0.9
        state["confidence_score"] = confidence
        state["metadata"]["confidence"] = confidence
        
        logger.info(f"Confidence score: {confidence}")
        return state
    
    def _is_confident(self, state: ConversationState) -> Literal["confident", "uncertain"]:
        """Router for confidence-based branching."""
        return "confident" if state["confidence_score"] > 0.6 else "uncertain"
    
    async def _fallback_response(self, state: ConversationState) -> ConversationState:
        """Provide fallback when confidence is low."""
        logger.info("Providing fallback response")
        
        fallback = (
            "I'm not entirely confident in my previous answer. "
            "Let me try to help in a different way:\n\n"
            f"{state['answer']}\n\n"
            "Would you like me to search for more specific information? "
            "Please try rephrasing your question or asking for specific details."
        )
        
        state["answer"] = fallback
        state["metadata"]["fallback_applied"] = True
        
        return state
    
    async def execute(
        self,
        query: str,
        conversation_id: str,
        top_k: int = 5,
    ) -> ConversationState:
        """
        Execute the conversation workflow.
        
        Args:
            query: User's query
            conversation_id: Conversation identifier
            top_k: Number of results to retrieve
            
        Returns:
            Final state with answer and metadata
        """
        logger.info(f"Executing conversation workflow for: {query[:50]}...")
        
        # Load conversation history
        conversation = await self.conversation_repository.get_by_id(conversation_id)
        history = []
        if conversation:
            messages = await self.conversation_repository.get_messages(conversation_id)
            history = messages[-10:]  # Last 10 messages
        
        # Initialize state
        initial_state: ConversationState = {
            "conversation_id": conversation_id,
            "query": query,
            "conversation_history": history,
            "search_results": None,
            "needs_retrieval": False,
            "answer": "",
            "confidence_score": 0.0,
            "metadata": {
                "top_k": top_k,
            },
        }
        
        # Execute graph
        final_state = await self.graph.ainvoke(initial_state)
        
        logger.info("Conversation workflow completed")
        return final_state
