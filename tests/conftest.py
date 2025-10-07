"""Test configuration and fixtures."""
import pytest
from fastapi.testclient import TestClient

from src.main import app


@pytest.fixture
def client():
    """Test client fixture."""
    return TestClient(app)


@pytest.fixture
def test_data():
    """Test data fixture."""
    return {
        "document": {
            "content": "This is a test document about machine learning.",
            "source": "test_source.txt",
            "metadata": {"category": "test"},
        },
        "query": {
            "query": "What is machine learning?",
            "top_k": 3,
            "temperature": 0.7,
        },
    }
