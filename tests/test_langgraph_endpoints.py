"""
Example tests for LangGraph endpoints.

Run with: pytest tests/test_langgraph_endpoints.py -v
"""
import pytest
from httpx import AsyncClient
from uuid import uuid4


class TestLangGraphEndpoints:
    """Test LangGraph workflow endpoints."""
    
    @pytest.mark.asyncio
    async def test_query_langgraph_basic(self, client: AsyncClient):
        """Test basic LangGraph RAG workflow endpoint."""
        response = await client.post(
            "/api/v1/chat/query-langgraph",
            json={
                "query": "What is the main topic of the documents?",
                "top_k": 5,
                "temperature": 0.7,
            },
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Verify response structure
        assert "answer" in data
        assert "sources" in data
        assert "metadata" in data
        
        # Verify LangGraph metadata
        assert data["metadata"]["workflow_type"] == "langgraph"
        assert "nodes_executed" in data["metadata"]
        assert len(data["metadata"]["nodes_executed"]) == 4
        assert data["metadata"]["nodes_executed"] == [
            "embed_query",
            "retrieve",
            "rerank",
            "generate",
        ]
    
    @pytest.mark.asyncio
    async def test_conversation_langgraph_retrieval_mode(
        self, 
        client: AsyncClient,
    ):
        """Test conversational LangGraph with retrieval mode."""
        conversation_id = str(uuid4())
        
        response = await client.post(
            "/api/v1/chat/conversation-langgraph",
            json={
                "query": "According to the document, what are the key features?",
                "conversation_id": conversation_id,
                "top_k": 5,
            },
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Verify response
        assert "answer" in data
        assert "sources" in data
        assert "metadata" in data
        
        # Verify workflow metadata
        assert data["metadata"]["workflow_type"] == "langgraph_conversation"
        assert data["metadata"]["needs_retrieval"] is True
        assert "confidence_score" in data["metadata"]
        assert data["metadata"]["classification"] == "retrieval"
    
    @pytest.mark.asyncio
    async def test_conversation_langgraph_conversational_mode(
        self, 
        client: AsyncClient,
    ):
        """Test conversational LangGraph with pure conversation."""
        conversation_id = str(uuid4())
        
        response = await client.post(
            "/api/v1/chat/conversation-langgraph",
            json={
                "query": "How are you today?",
                "conversation_id": conversation_id,
                "top_k": 5,
            },
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Verify response
        assert "answer" in data
        assert "metadata" in data
        
        # Verify workflow metadata
        assert data["metadata"]["workflow_type"] == "langgraph_conversation"
        assert data["metadata"]["needs_retrieval"] is False
        assert data["metadata"]["classification"] == "conversational"
        
        # Conversational mode should not have search results
        assert len(data["sources"]) == 0
    
    @pytest.mark.asyncio
    async def test_conversation_langgraph_missing_conversation_id(
        self, 
        client: AsyncClient,
    ):
        """Test that conversation endpoint requires conversation_id."""
        response = await client.post(
            "/api/v1/chat/conversation-langgraph",
            json={
                "query": "Test query",
                "top_k": 5,
            },
        )
        
        assert response.status_code == 400
        assert "conversation_id is required" in response.json()["detail"]
    
    @pytest.mark.asyncio
    async def test_conversation_langgraph_multi_turn(
        self, 
        client: AsyncClient,
    ):
        """Test multi-turn conversation with context."""
        conversation_id = str(uuid4())
        
        # First turn - ask about documents
        response1 = await client.post(
            "/api/v1/chat/conversation-langgraph",
            json={
                "query": "What is the main topic in the documents?",
                "conversation_id": conversation_id,
                "top_k": 5,
            },
        )
        
        assert response1.status_code == 200
        data1 = response1.json()
        assert data1["metadata"]["needs_retrieval"] is True
        
        # Second turn - follow up question
        response2 = await client.post(
            "/api/v1/chat/conversation-langgraph",
            json={
                "query": "Tell me more about that",
                "conversation_id": conversation_id,
                "top_k": 5,
            },
        )
        
        assert response2.status_code == 200
        data2 = response2.json()
        
        # Should maintain retrieval context from previous turn
        assert data2["metadata"]["needs_retrieval"] is True
    
    @pytest.mark.asyncio
    async def test_confidence_fallback(self, client: AsyncClient):
        """Test that low confidence triggers fallback response."""
        conversation_id = str(uuid4())
        
        # Ask an ambiguous question that might trigger low confidence
        response = await client.post(
            "/api/v1/chat/conversation-langgraph",
            json={
                "query": "huh?",
                "conversation_id": conversation_id,
                "top_k": 5,
            },
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Check if fallback was applied (low confidence)
        if data["metadata"]["confidence_score"] < 0.6:
            assert data["metadata"].get("fallback_applied") is True
            # Fallback response should contain helpful guidance
            assert (
                "not entirely confident" in data["answer"].lower() or
                "try rephrasing" in data["answer"].lower()
            )


class TestLangGraphWorkflowComparison:
    """Compare LangGraph vs Use Case approaches."""
    
    @pytest.mark.asyncio
    async def test_basic_vs_langgraph_same_query(
        self, 
        client: AsyncClient,
    ):
        """Verify both approaches return valid responses for same query."""
        query = "What are the key features?"
        
        # Basic use case endpoint
        response1 = await client.post(
            "/api/v1/chat/query",
            json={"query": query, "top_k": 5},
        )
        
        # LangGraph endpoint
        response2 = await client.post(
            "/api/v1/chat/query-langgraph",
            json={"query": query, "top_k": 5},
        )
        
        assert response1.status_code == 200
        assert response2.status_code == 200
        
        data1 = response1.json()
        data2 = response2.json()
        
        # Both should return answers
        assert data1["answer"]
        assert data2["answer"]
        
        # Both should have sources
        assert len(data1["sources"]) > 0
        assert len(data2["sources"]) > 0
        
        # LangGraph should have additional metadata
        assert "workflow_type" in data2["metadata"]
        assert "nodes_executed" in data2["metadata"]


# Pytest fixtures (add to conftest.py)
"""
@pytest.fixture
async def client(app: FastAPI) -> AsyncGenerator[AsyncClient, None]:
    async with AsyncClient(app=app, base_url="http://test") as client:
        yield client

@pytest.fixture
async def app() -> FastAPI:
    from src.main import app
    return app
"""
