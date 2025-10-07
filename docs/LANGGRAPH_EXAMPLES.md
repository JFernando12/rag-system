# LangGraph Examples

This document explains the LangGraph implementations in the RAG system, showing how to use LangGraph for workflow orchestration.

## Overview

LangGraph is a library for building stateful, multi-actor applications with LLMs. It extends LangChain with graph-based workflows, enabling:

- **State management**: Track data across multiple processing steps
- **Conditional routing**: Branch logic based on runtime conditions  
- **Complex workflows**: Multi-node pipelines with arbitrary topology
- **Observability**: Built-in hooks for monitoring and debugging

## Example 1: Basic RAG Workflow

**File**: `src/workflows/rag_workflow.py`  
**Endpoint**: `POST /api/v1/chat/query-langgraph`

### Description

A simple 4-node linear pipeline demonstrating LangGraph basics:

```
embed_query → retrieve → rerank → generate → END
```

### Nodes

1. **embed_query**: Converts text query to embedding vector
2. **retrieve**: Searches vector store with embedding  
3. **rerank**: Sorts results by relevance score
4. **generate**: Creates final answer with LLM

### State

```python
class RAGState(TypedDict):
    query: str
    query_embedding: Optional[List[float]]
    search_results: List[SearchResult]
    context: str
    answer: str
    metadata: dict
```

### Usage

```bash
curl -X POST http://localhost:8000/api/v1/chat/query-langgraph \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What is the main topic of the document?",
    "top_k": 5,
    "temperature": 0.7
  }'
```

### Response

```json
{
  "answer": "According to the documents...",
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

### Key Features

- **Linear flow**: Simple sequential execution
- **State persistence**: Each node updates shared state
- **Type safety**: TypedDict ensures state schema consistency
- **Modular**: Easy to add/remove nodes

---

## Example 2: Advanced Conversational Workflow

**File**: `src/workflows/conversation_workflow.py`  
**Endpoint**: `POST /api/v1/chat/conversation-langgraph`

### Description

An advanced workflow with conditional routing and quality checks:

```
                    ┌─→ retrieve → generate_with_context ─┐
classify_query ──┤                                        ├─→ check_confidence ──┬─→ END
                    └─→ generate_conversational ──────────┘                       └─→ fallback_response → END
```

### Nodes

1. **classify_query**: Determines if retrieval is needed
2. **retrieve**: Fetches relevant documents (conditional)
3. **generate_with_context**: LLM with document context
4. **generate_conversational**: LLM without retrieval
5. **check_confidence**: Evaluates answer quality
6. **fallback_response**: Provides help when uncertain

### Conditional Edges

#### Route 1: Query Classification

```python
def _should_retrieve(state) -> Literal["retrieve", "conversational"]:
    return "retrieve" if state["needs_retrieval"] else "conversational"
```

Decides whether to use document retrieval or pure conversation based on:
- Presence of retrieval keywords ("document", "according to", etc.)
- Conversation history context
- Query pattern analysis

#### Route 2: Confidence Check

```python
def _is_confident(state) -> Literal["confident", "uncertain"]:
    return "confident" if state["confidence_score"] > 0.6 else "uncertain"
```

Routes to fallback handler if confidence is low.

### State

```python
class ConversationState(TypedDict):
    conversation_id: str
    query: str
    conversation_history: List[Message]
    search_results: Optional[List[SearchResult]]
    needs_retrieval: bool
    answer: str
    confidence_score: float
    metadata: dict
```

### Usage

```bash
curl -X POST http://localhost:8000/api/v1/chat/conversation-langgraph \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Tell me more about that",
    "conversation_id": "550e8400-e29b-41d4-a716-446655440000",
    "top_k": 5
  }'
```

### Example Flow 1: Retrieval Mode

**Query**: "According to the document, what is the main conclusion?"

```
1. classify_query
   → needs_retrieval = true
   
2. retrieve
   → search_results = [doc1, doc2, doc3]
   
3. generate_with_context
   → answer = "The main conclusion is..."
   → confidence_score = 0.9
   
4. check_confidence
   → route = "confident"
   
5. END
```

### Example Flow 2: Conversational Mode with Fallback

**Query**: "How are you today?"

```
1. classify_query
   → needs_retrieval = false
   
2. generate_conversational
   → answer = "I'm doing well, thanks!"
   → confidence_score = 0.5 (short answer)
   
3. check_confidence
   → route = "uncertain"
   
4. fallback_response
   → answer = "I'm not entirely confident... Would you like me to..."
   
5. END
```

### Key Features

- **Conditional routing**: Different paths based on query type
- **Conversation context**: Tracks multi-turn history
- **Quality assurance**: Confidence checking prevents bad answers
- **Fallback handling**: Graceful degradation when uncertain
- **Stateful**: Maintains conversation state across turns

---

## Comparison: Use Case vs LangGraph

### When to Use Use Cases (Current Default)

```python
# src/application/use_cases/query_rag.py
class QueryRAGUseCase:
    async def execute(self, query: Query) -> RAGResponse:
        # Simple linear flow
        embedding = await self.embedding_service.embed_text(query.text)
        results = await self.vector_store.search(embedding.vector)
        answer = await self.llm_service.generate(messages)
        return RAGResponse(answer=answer, sources=results)
```

**Pros**:
- Simple and straightforward
- Easy to understand and maintain
- Less overhead
- Good for linear workflows

**Cons**:
- No built-in state management
- Hard to add conditional logic
- No automatic observability
- Difficult to handle complex branching

### When to Use LangGraph

```python
# src/workflows/conversation_workflow.py
workflow = StateGraph(ConversationState)
workflow.add_node("classify", classify_query)
workflow.add_conditional_edges("classify", should_retrieve, {...})
```

**Pros**:
- Explicit state management
- Easy conditional routing
- Built-in observability with LangSmith
- Visual workflow representation
- Supports complex multi-agent patterns
- Human-in-the-loop ready

**Cons**:
- More complex setup
- Steeper learning curve
- Additional dependency

---

## LangGraph Best Practices

### 1. State Design

Keep state minimal and well-typed:

```python
class MyState(TypedDict):
    # Required fields
    query: str
    answer: str
    
    # Optional fields with defaults
    metadata: dict  # = {}
    
    # Use Optional for conditional fields
    search_results: Optional[List[SearchResult]]
```

### 2. Node Responsibilities

Each node should have a single responsibility:

```python
async def _embed_query(state: MyState) -> MyState:
    """Only handles embedding - nothing else."""
    embedding = await self.embedding_service.embed_text(state["query"])
    state["query_embedding"] = embedding.vector
    return state
```

### 3. Conditional Routing

Use clear, testable router functions:

```python
def _should_retrieve(state: MyState) -> Literal["yes", "no"]:
    """Router function - pure logic, no side effects."""
    return "yes" if state["needs_retrieval"] else "no"
```

### 4. Error Handling

Handle errors within nodes:

```python
async def _retrieve(state: MyState) -> MyState:
    try:
        results = await self.vector_store.search(...)
        state["search_results"] = results
    except Exception as e:
        logger.error(f"Retrieval failed: {e}")
        state["search_results"] = []
        state["metadata"]["error"] = str(e)
    return state
```

### 5. Observability

Add metadata for monitoring:

```python
state["metadata"]["node"] = "retrieve"
state["metadata"]["duration"] = time.time() - start_time
state["metadata"]["num_results"] = len(results)
```

---

## Testing LangGraph Workflows

### Unit Test Individual Nodes

```python
async def test_classify_query():
    workflow = ConversationWorkflow(...)
    state = {"query": "What is in the document?", ...}
    
    result = await workflow._classify_query(state)
    
    assert result["needs_retrieval"] is True
    assert result["metadata"]["classification"] == "retrieval"
```

### Integration Test Full Flow

```python
async def test_full_workflow():
    workflow = ConversationWorkflow(...)
    
    result = await workflow.execute(
        query="According to the doc...",
        conversation_id="test-123",
    )
    
    assert result["answer"]
    assert result["confidence_score"] > 0.0
    assert "workflow_type" in result["metadata"]
```

### Test Conditional Routes

```python
def test_should_retrieve_router():
    workflow = ConversationWorkflow(...)
    
    # Retrieval case
    state1 = {"needs_retrieval": True}
    assert workflow._should_retrieve(state1) == "retrieve"
    
    # Conversational case
    state2 = {"needs_retrieval": False}
    assert workflow._should_retrieve(state2) == "conversational"
```

---

## LangSmith Integration

LangGraph automatically integrates with LangSmith for observability:

```python
# .env
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=your-api-key
LANGCHAIN_PROJECT=rag-system
```

This provides:
- Visual workflow execution traces
- Node-level timing and outputs
- Error tracking and debugging
- Performance analytics

---

## Next Steps

### Add Your Own Workflows

1. Create new workflow file in `src/workflows/`
2. Define state with `TypedDict`
3. Create workflow class with `StateGraph`
4. Add nodes and edges
5. Compile graph
6. Create API endpoint in `src/api/v1/endpoints/`

### Example: Document Validation Workflow

```python
class ValidationState(TypedDict):
    document_id: str
    content: str
    is_valid: bool
    errors: List[str]

class DocumentValidationWorkflow:
    def _build_graph(self):
        workflow = StateGraph(ValidationState)
        workflow.add_node("check_format", self._check_format)
        workflow.add_node("check_content", self._check_content)
        workflow.add_node("check_metadata", self._check_metadata)
        
        workflow.set_entry_point("check_format")
        workflow.add_edge("check_format", "check_content")
        workflow.add_edge("check_content", "check_metadata")
        workflow.add_edge("check_metadata", END)
        
        return workflow.compile()
```

---

## Resources

- **LangGraph Documentation**: https://langchain-ai.github.io/langgraph/
- **LangSmith**: https://smith.langchain.com/
- **Examples**: https://github.com/langchain-ai/langgraph/tree/main/examples
- **Architecture Guide**: `docs/ARCHITECTURE.md`
- **API Documentation**: `docs/API.md`
