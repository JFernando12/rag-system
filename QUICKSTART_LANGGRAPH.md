# LangGraph Quick Start Guide

## 🚀 Get Started in 5 Minutes

This guide will get you up and running with the LangGraph examples.

---

## Prerequisites

✅ Python 3.11+  
✅ Dependencies installed: `pip install -r requirements.txt`  
✅ Environment configured: `.env` file with API keys  
✅ Database running: PostgreSQL + migrations applied  
✅ Server running: `uvicorn src.main:app --reload`

---

## Step 1: Start the Server

```bash
# Make sure you're in the project root
cd rag-system

# Start FastAPI server
uvicorn src.main:app --reload
```

You should see:
```
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Started reloader process [12345] using StatReload
INFO:     Started server process [12346]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

---

## Step 2: Test the Health Endpoint

```bash
curl http://localhost:8000/health
```

Expected response:
```json
{
  "status": "healthy",
  "version": "1.0.0"
}
```

---

## Step 3: Try the Basic LangGraph Endpoint

```bash
curl -X POST http://localhost:8000/api/v1/chat/query-langgraph \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What is retrieval-augmented generation?",
    "top_k": 5,
    "temperature": 0.7
  }'
```

**What this does:**
- Runs a 4-node LangGraph workflow
- `embed_query` → `retrieve` → `rerank` → `generate`
- Returns answer with sources and workflow metadata

**Expected response:**
```json
{
  "answer": "Retrieval-Augmented Generation (RAG) is...",
  "sources": [
    {
      "chunk_id": "uuid",
      "document_id": "uuid",
      "content": "...",
      "score": 0.95,
      "source": "document.pdf"
    }
  ],
  "metadata": {
    "workflow_type": "langgraph",
    "nodes_executed": ["embed_query", "retrieve", "rerank", "generate"]
  }
}
```

---

## Step 4: Try the Advanced Conversational Endpoint

First, create a conversation:

```bash
curl -X POST http://localhost:8000/api/v1/conversations \
  -H "Content-Type: application/json" \
  -d '{
    "title": "RAG Discussion",
    "metadata": {"topic": "architecture"}
  }'
```

Save the `id` from the response, then use it:

```bash
# Replace with your actual conversation ID
CONVERSATION_ID="550e8400-e29b-41d4-a716-446655440000"

curl -X POST http://localhost:8000/api/v1/chat/conversation-langgraph \
  -H "Content-Type: application/json" \
  -d "{
    \"query\": \"According to the documentation, what is clean architecture?\",
    \"conversation_id\": \"$CONVERSATION_ID\",
    \"top_k\": 5
  }"
```

**What this does:**
- Classifies query type (retrieval vs conversational)
- Routes through conditional workflow
- Checks confidence and applies fallback if needed
- Maintains conversation context

**Expected response:**
```json
{
  "answer": "Clean architecture is...",
  "sources": [...],
  "conversation_id": "550e8400-e29b-41d4-a716-446655440000",
  "metadata": {
    "workflow_type": "langgraph_conversation",
    "classification": "retrieval",
    "needs_retrieval": true,
    "confidence_score": 0.9,
    "fallback_applied": false,
    "generation_type": "with_context"
  }
}
```

---

## Step 5: Run the Interactive Demo

```bash
python scripts/demo_langgraph.py
```

This will run 4 demo scenarios:
1. ✅ Basic LangGraph workflow
2. ✅ Conversational workflow with multi-turn
3. ✅ Comparison: Use Case vs LangGraph
4. ✅ Confidence checking and fallback

**Example output:**
```
================================================================================
LangGraph Examples - Interactive Demo
================================================================================

✅ Server is running!

================================================================================
DEMO 1: Basic LangGraph RAG Workflow
================================================================================

This demonstrates a simple 4-node pipeline:
  embed_query → retrieve → rerank → generate

✅ Success!

Answer: The main features of this system include...

Sources found: 5

Workflow metadata:
  - Type: langgraph
  - Nodes executed: embed_query, retrieve, rerank, generate

...
```

---

## Step 6: Explore the Documentation

### API Documentation
Open in browser:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### LangGraph Examples
```bash
# Comprehensive guide with examples
docs/LANGGRAPH_EXAMPLES.md

# Visual workflow diagrams
docs/WORKFLOW_DIAGRAMS.md

# Implementation summary
LANGGRAPH_IMPLEMENTATION.md
```

---

## Common Use Cases

### Use Case 1: Simple Question-Answer

**Endpoint**: `POST /api/v1/chat/query-langgraph`

```bash
curl -X POST http://localhost:8000/api/v1/chat/query-langgraph \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What are the benefits of using FastAPI?",
    "top_k": 3
  }'
```

**When to use:**
- Single-turn questions
- Need workflow observability
- Want state management
- Require modular pipeline

---

### Use Case 2: Multi-Turn Conversation

**Endpoint**: `POST /api/v1/chat/conversation-langgraph`

```bash
# Turn 1
curl -X POST http://localhost:8000/api/v1/chat/conversation-langgraph \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What is the main topic of the documents?",
    "conversation_id": "abc-123",
    "top_k": 5
  }'

# Turn 2 (follows up on Turn 1)
curl -X POST http://localhost:8000/api/v1/chat/conversation-langgraph \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Can you elaborate on that?",
    "conversation_id": "abc-123",
    "top_k": 5
  }'

# Turn 3 (pure conversation)
curl -X POST http://localhost:8000/api/v1/chat/conversation-langgraph \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Thank you!",
    "conversation_id": "abc-123",
    "top_k": 5
  }'
```

**When to use:**
- Multi-turn conversations
- Context-dependent queries
- Need intelligent routing
- Quality assurance required

---

### Use Case 3: Python Client

```python
import asyncio
import httpx

async def query_langgraph():
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "http://localhost:8000/api/v1/chat/query-langgraph",
            json={
                "query": "What is the architecture?",
                "top_k": 5,
                "temperature": 0.7,
            },
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"Answer: {data['answer']}")
            print(f"Sources: {len(data['sources'])}")
            print(f"Workflow: {data['metadata']['workflow_type']}")
        else:
            print(f"Error: {response.status_code}")

asyncio.run(query_langgraph())
```

---

## Troubleshooting

### Error: "Cannot connect to server"

**Problem:** Server is not running

**Solution:**
```bash
uvicorn src.main:app --reload
```

---

### Error: "conversation_id is required"

**Problem:** Using conversation endpoint without conversation_id

**Solution:**
```bash
# Create conversation first
curl -X POST http://localhost:8000/api/v1/conversations \
  -H "Content-Type: application/json" \
  -d '{"title": "My Conversation"}'

# Use the returned ID in your request
```

---

### Error: Import errors in console

**Problem:** Dependencies not installed

**Solution:**
```bash
pip install -r requirements.txt
```

---

### No documents in search results

**Problem:** No documents ingested yet

**Solution:**
```bash
# Ingest a document first
curl -X POST http://localhost:8000/api/v1/documents/ingest \
  -F "file=@your_document.pdf" \
  -F 'metadata={"source":"manual"}'
```

---

## Next Steps

### 1. Ingest Your Own Documents

```bash
curl -X POST http://localhost:8000/api/v1/documents/ingest \
  -F "file=@document.pdf" \
  -F 'metadata={"source":"your_source","category":"technical"}'
```

### 2. Customize Workflows

Edit `src/workflows/conversation_workflow.py`:
- Modify classification logic
- Adjust confidence thresholds
- Add new nodes
- Create custom routing

### 3. Add LangSmith Monitoring

In `.env`:
```bash
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=your-api-key
LANGCHAIN_PROJECT=your-project-name
```

Then view traces at: https://smith.langchain.com/

### 4. Run Tests

```bash
# Run LangGraph endpoint tests
pytest tests/test_langgraph_endpoints.py -v

# Run all tests
pytest tests/ -v
```

### 5. Create Custom Workflows

Follow the pattern in `src/workflows/conversation_workflow.py`:

```python
from langgraph.graph import StateGraph, END
from typing import TypedDict

class MyState(TypedDict):
    input: str
    output: str

class MyWorkflow:
    def _build_graph(self):
        workflow = StateGraph(MyState)
        workflow.add_node("process", self._process)
        workflow.set_entry_point("process")
        workflow.add_edge("process", END)
        return workflow.compile()
    
    async def _process(self, state: MyState) -> MyState:
        state["output"] = f"Processed: {state['input']}"
        return state
```

---

## Resources

- **Full Documentation**: `docs/LANGGRAPH_EXAMPLES.md`
- **Workflow Diagrams**: `docs/WORKFLOW_DIAGRAMS.md`
- **Implementation Summary**: `LANGGRAPH_IMPLEMENTATION.md`
- **API Docs**: http://localhost:8000/docs
- **LangGraph Docs**: https://langchain-ai.github.io/langgraph/
- **LangSmith**: https://smith.langchain.com/

---

## Quick Reference

| Endpoint | Purpose | Conversation ID | Routing |
|----------|---------|----------------|---------|
| `/chat/query` | Basic Use Case | Optional | None |
| `/chat/query-langgraph` | Basic LangGraph | Optional | Linear |
| `/chat/conversation-langgraph` | Advanced LangGraph | **Required** | Conditional |

---

Happy coding! 🎉

For questions or issues, see the full documentation in `docs/LANGGRAPH_EXAMPLES.md`.
