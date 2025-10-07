"""LangGraph workflows for RAG orchestration."""
from typing import Any, Dict, List, TypedDict

from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage
from langgraph.graph import END, StateGraph

from ..domain.services import IEmbeddingService, ILLMService
from ..domain.value_objects import SearchResult


class RAGState(TypedDict):
    """State for RAG workflow."""
    
    query: str
    conversation_history: List[BaseMessage]
    search_results: List[SearchResult]
    context: str
    answer: str
    metadata: Dict[str, Any]


class RAGWorkflow:
    """LangGraph workflow for RAG system."""

    def __init__(
        self,
        embedding_service: IEmbeddingService,
        llm_service: ILLMService,
        vector_store: Any,
    ) -> None:
        """Initialize RAG workflow.
        
        Args:
            embedding_service: Embedding generation service
            llm_service: LLM service
            vector_store: Vector store repository
        """
        self.embedding_service = embedding_service
        self.llm_service = llm_service
        self.vector_store = vector_store
        
        # Build the workflow graph
        self.graph = self._build_graph()

    def _build_graph(self) -> StateGraph:
        """Build the LangGraph workflow.
        
        Returns:
            Compiled StateGraph
        """
        workflow = StateGraph(RAGState)
        
        # Add nodes
        workflow.add_node("embed_query", self._embed_query)
        workflow.add_node("retrieve", self._retrieve)
        workflow.add_node("rerank", self._rerank)
        workflow.add_node("generate", self._generate)
        
        # Add edges
        workflow.set_entry_point("embed_query")
        workflow.add_edge("embed_query", "retrieve")
        workflow.add_edge("retrieve", "rerank")
        workflow.add_edge("rerank", "generate")
        workflow.add_edge("generate", END)
        
        return workflow.compile()

    async def _embed_query(self, state: RAGState) -> RAGState:
        """Embed the user query.
        
        Args:
            state: Current workflow state
            
        Returns:
            Updated state
        """
        query_embedding = await self.embedding_service.embed_text(state["query"])
        state["metadata"]["query_embedding"] = query_embedding.vector
        return state

    async def _retrieve(self, state: RAGState) -> RAGState:
        """Retrieve relevant documents.
        
        Args:
            state: Current workflow state
            
        Returns:
            Updated state
        """
        top_k = state["metadata"].get("top_k", 10)
        
        search_results = await self.vector_store.search(
            query_embedding=state["metadata"]["query_embedding"],
            top_k=top_k,
        )
        
        state["search_results"] = search_results
        state["metadata"]["num_retrieved"] = len(search_results)
        return state

    async def _rerank(self, state: RAGState) -> RAGState:
        """Rerank and filter results.
        
        Args:
            state: Current workflow state
            
        Returns:
            Updated state
        """
        # Simple reranking: keep top results above threshold
        threshold = state["metadata"].get("score_threshold", 0.7)
        final_k = state["metadata"].get("final_k", 5)
        
        filtered_results = [
            result for result in state["search_results"]
            if result.score >= threshold
        ]
        
        # Take top final_k results
        state["search_results"] = filtered_results[:final_k]
        state["metadata"]["num_after_rerank"] = len(state["search_results"])
        
        # Build context
        context_parts = []
        for idx, result in enumerate(state["search_results"], 1):
            source_info = f" (Source: {result.source})" if result.source else ""
            context_parts.append(
                f"[{idx}]{source_info}\n{result.content}\n"
            )
        
        state["context"] = "\n---\n".join(context_parts)
        return state

    async def _generate(self, state: RAGState) -> RAGState:
        """Generate final answer.
        
        Args:
            state: Current workflow state
            
        Returns:
            Updated state
        """
        # Build messages
        messages = []
        
        # System message
        system_msg = SystemMessage(
            content=(
                "You are a helpful AI assistant. Use the following context to answer "
                "the user's question. If you cannot answer based on the context, say so. "
                "Always cite your sources when possible.\n\n"
                f"Context:\n{state['context']}"
            )
        )
        messages.append(system_msg)
        
        # Add conversation history
        messages.extend(state.get("conversation_history", []))
        
        # Add current query
        messages.append(HumanMessage(content=state["query"]))
        
        # Note: This is a simplified version. In production, you'd convert messages
        # to the format expected by your LLM service
        # For now, we'll use the simpler generate_with_context method
        
        answer = await self.llm_service.generate_with_context(
            query=state["query"],
            context=state["context"],
            conversation_history=None,  # Would need to convert BaseMessage to Message
            temperature=state["metadata"].get("temperature", 0.7),
            max_tokens=state["metadata"].get("max_tokens", 1000),
        )
        
        state["answer"] = answer
        return state

    async def execute(self, state: RAGState) -> RAGState:
        """Execute the workflow.
        
        Args:
            state: Initial workflow state
            
        Returns:
            Final state with answer
        """
        return await self.graph.ainvoke(state)
