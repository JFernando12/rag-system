"""Chat and query endpoints."""
import logging
from typing import AsyncIterator

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from ....application.dtos import QueryRequest, QueryResponse, SourceDocument
from ....application.use_cases import QueryRAGUseCase
from ....domain.value_objects import Query
from ....infrastructure.database import get_db
from ....workflows.rag_workflow import RAGWorkflow
from ....workflows.conversation_workflow import ConversationWorkflow

router = APIRouter(prefix="/chat", tags=["chat"])
logger = logging.getLogger(__name__)


@router.post("/query", response_model=QueryResponse)
async def query_rag(
    request: QueryRequest,
    session: AsyncSession = Depends(get_db),
) -> QueryResponse:
    """Query the RAG system."""
    from ....api.v1.dependencies import get_query_use_case
    
    use_case = await get_query_use_case(session)
    
    # Create query value object
    query = Query(
        text=request.query,
        top_k=request.top_k,
        temperature=request.temperature,
        max_tokens=request.max_tokens,
        conversation_id=str(request.conversation_id) if request.conversation_id else None,
    )
    
    try:
        response = await use_case.execute(query)
        
        # Convert to DTO
        return QueryResponse(
            answer=response.answer,
            sources=[
                SourceDocument(
                    chunk_id=source.chunk_id,
                    document_id=source.document_id,
                    content=source.content,
                    score=source.score,
                    source=source.source,
                )
                for source in response.sources
            ],
            conversation_id=request.conversation_id,
            metadata=response.metadata,
        )
    except Exception as e:
        logger.error(f"Error processing query: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing query: {str(e)}",
        )


@router.post("/stream")
async def stream_query(
    request: QueryRequest,
    session: AsyncSession = Depends(get_db),
) -> StreamingResponse:
    """Stream RAG system response."""
    from ....api.v1.dependencies import get_llm_service, get_embedding_service, get_vector_store
    
    embedding_service = get_embedding_service()
    llm_service = get_llm_service()
    vector_store = get_vector_store()
    
    async def generate() -> AsyncIterator[str]:
        try:
            # Generate query embedding
            query_embedding = await embedding_service.embed_text(request.query)
            
            # Search vector store
            search_results = await vector_store.search(
                query_embedding=query_embedding.vector,
                top_k=request.top_k,
            )
            
            # Build context
            context_parts = []
            for idx, result in enumerate(search_results, 1):
                source_info = f" (Source: {result.source})" if result.source else ""
                context_parts.append(
                    f"[{idx}]{source_info}\n{result.content}\n"
                )
            context = "\n---\n".join(context_parts)
            
            # Stream response
            from ....domain.entities import Message, MessageRole
            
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
            
            user_message = Message(
                conversation_id=None,
                role=MessageRole.USER,
                content=request.query,
            )
            
            async for chunk in llm_service.generate_stream(
                messages=[system_message, user_message],
                temperature=request.temperature,
                max_tokens=request.max_tokens,
            ):
                yield chunk
                
        except Exception as e:
            logger.error(f"Error streaming response: {e}", exc_info=True)
            yield f"\n\nError: {str(e)}"
    
    return StreamingResponse(generate(), media_type="text/plain")


@router.post("/query-langgraph", response_model=QueryResponse)
async def query_rag_with_langgraph(
    request: QueryRequest,
    session: AsyncSession = Depends(get_db),
) -> QueryResponse:
    """
    Query the RAG system using LangGraph workflow.
    
    This endpoint demonstrates the LangGraph StateGraph implementation with:
    - State management across workflow nodes
    - 4-node pipeline: embed_query → retrieve → rerank → generate
    - Automatic state transitions
    - Built-in observability hooks
    """
    from ....api.v1.dependencies import (
        get_embedding_service,
        get_llm_service,
        get_vector_store,
        get_chunk_repository,
    )
    
    try:
        # Initialize dependencies
        embedding_service = get_embedding_service()
        llm_service = get_llm_service()
        vector_store = get_vector_store()
        chunk_repository = await get_chunk_repository(session)
        
        # Create LangGraph workflow
        workflow = RAGWorkflow(
            embedding_service=embedding_service,
            llm_service=llm_service,
            vector_store=vector_store,
            chunk_repository=chunk_repository,
        )
        
        # Execute workflow - this runs through the state graph:
        # 1. embed_query: converts text to embedding vector
        # 2. retrieve: searches vector store with embedding
        # 3. rerank: sorts and filters results by relevance
        # 4. generate: creates final answer with LLM
        result = await workflow.execute(
            query=request.query,
            top_k=request.top_k,
            temperature=request.temperature,
            max_tokens=request.max_tokens,
        )
        
        # Convert workflow result to API response
        return QueryResponse(
            answer=result["answer"],
            sources=[
                SourceDocument(
                    chunk_id=source.chunk_id,
                    document_id=source.document_id,
                    content=source.content,
                    score=source.score,
                    source=source.source,
                )
                for source in result["search_results"]
            ],
            conversation_id=request.conversation_id,
            metadata={
                **result.get("metadata", {}),
                "workflow_type": "langgraph",
                "nodes_executed": ["embed_query", "retrieve", "rerank", "generate"],
            },
        )
        
    except Exception as e:
        logger.error(f"Error processing LangGraph query: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing LangGraph query: {str(e)}",
        )


@router.post("/conversation-langgraph", response_model=QueryResponse)
async def conversation_with_langgraph(
    request: QueryRequest,
    session: AsyncSession = Depends(get_db),
) -> QueryResponse:
    """
    Advanced conversational RAG using LangGraph with conditional logic.
    
    This endpoint demonstrates LangGraph's advanced features:
    - **Conditional routing**: Decides whether to retrieve documents or answer conversationally
    - **State management**: Tracks conversation history and context across turns
    - **Multi-node branching**: Different paths based on query classification
    - **Confidence checking**: Validates answer quality and provides fallbacks
    - **Human-in-the-loop ready**: Can pause for clarification when uncertain
    
    Flow:
    1. classify_query → Determines if retrieval is needed
    2a. Retrieval path: retrieve → generate_with_context
    2b. Conversational path: generate_conversational
    3. check_confidence → Evaluates answer quality
    4a. High confidence → Return answer
    4b. Low confidence → Apply fallback → Return answer
    
    This is more sophisticated than the basic RAG workflow and shows
    LangGraph's power for complex, stateful workflows.
    """
    from ....api.v1.dependencies import (
        get_embedding_service,
        get_llm_service,
        get_vector_store,
        get_chunk_repository,
        get_conversation_repository,
    )
    
    try:
        # Validate conversation_id
        if not request.conversation_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="conversation_id is required for this endpoint",
            )
        
        # Initialize dependencies
        embedding_service = get_embedding_service()
        llm_service = get_llm_service()
        vector_store = get_vector_store()
        chunk_repository = await get_chunk_repository(session)
        conversation_repository = await get_conversation_repository(session)
        
        # Create advanced LangGraph workflow
        workflow = ConversationWorkflow(
            embedding_service=embedding_service,
            llm_service=llm_service,
            vector_store=vector_store,
            chunk_repository=chunk_repository,
            conversation_repository=conversation_repository,
        )
        
        # Execute workflow - runs through conditional state graph:
        # The graph will automatically:
        # - Classify the query type
        # - Route to appropriate generation strategy
        # - Check confidence and apply fallbacks if needed
        result = await workflow.execute(
            query=request.query,
            conversation_id=str(request.conversation_id),
            top_k=request.top_k,
        )
        
        # Convert workflow result to API response
        sources = []
        if result["search_results"]:
            sources = [
                SourceDocument(
                    chunk_id=source.chunk_id,
                    document_id=source.document_id,
                    content=source.content,
                    score=source.score,
                    source=source.source,
                )
                for source in result["search_results"]
            ]
        
        return QueryResponse(
            answer=result["answer"],
            sources=sources,
            conversation_id=request.conversation_id,
            metadata={
                **result.get("metadata", {}),
                "workflow_type": "langgraph_conversation",
                "confidence_score": result["confidence_score"],
                "needs_retrieval": result["needs_retrieval"],
            },
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing LangGraph conversation: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing LangGraph conversation: {str(e)}",
        )
