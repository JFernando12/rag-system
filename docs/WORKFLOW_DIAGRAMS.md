# LangGraph Workflow Diagrams

## Basic RAG Workflow

```
┌─────────────────────────────────────────────────────────────────┐
│                       Basic RAG Workflow                        │
│                    (query-langgraph endpoint)                   │
└─────────────────────────────────────────────────────────────────┘

User Query: "What are the main features?"
│
▼
┌──────────────────┐
│  embed_query     │  Convert query text to embedding vector
│                  │  using OpenAI text-embedding-3-large
│  Input: text     │
│  Output: vector  │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  retrieve        │  Search Pinecone vector store
│                  │  using cosine similarity
│  Input: vector   │
│  Output: chunks  │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  rerank          │  Sort results by relevance score
│                  │  Filter low-quality matches
│  Input: chunks   │
│  Output: sorted  │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  generate        │  Create final answer using GPT-4
│                  │  with retrieved context
│  Input: context  │
│  Output: answer  │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│       END        │  Return response to user
│                  │
│  Response:       │
│  - answer        │
│  - sources       │
│  - metadata      │
└──────────────────┘
```

---

## Advanced Conversational Workflow

```
┌─────────────────────────────────────────────────────────────────────┐
│                 Advanced Conversational Workflow                    │
│               (conversation-langgraph endpoint)                     │
└─────────────────────────────────────────────────────────────────────┘

User Query + Conversation History
│
▼
┌────────────────────────────┐
│   classify_query           │  Analyze query type:
│                            │  - Check for retrieval keywords
│   Input: query + history   │  - Examine conversation context
│   Output: classification   │  - Determine intent
└──────────┬─────────────────┘
           │
           │ Decision Point 1: needs_retrieval?
           │
    ┌──────┴──────┐
    │             │
    ▼             ▼
┌────────┐    ┌─────────────┐
│  YES   │    │     NO      │
│        │    │             │
▼        │    ▼             │
┌────────┴──────────┐   ┌───┴───────────────────┐
│   retrieve        │   │ generate_conversational│
│                   │   │                        │
│ 1. Generate embed │   │ 1. Build message hist  │
│ 2. Search Pinecone│   │ 2. Call LLM directly   │
│ 3. Get top-k docs │   │ 3. Generate answer     │
│                   │   │                        │
│ Output: chunks    │   │ Output: answer         │
└─────────┬─────────┘   └────────────┬───────────┘
          │                          │
          ▼                          │
┌─────────────────────┐              │
│generate_with_context│              │
│                     │              │
│ 1. Build context    │              │
│ 2. Format messages  │              │
│ 3. Call LLM w/ctx   │              │
│ 4. Generate answer  │              │
│                     │              │
│ Output: answer      │              │
└──────────┬──────────┘              │
           │                         │
           └─────────┬───────────────┘
                     │
                     ▼
           ┌───────────────────┐
           │ check_confidence  │  Evaluate answer quality:
           │                   │  - Check for uncertainty phrases
           │ Analyze:          │  - Verify answer length
           │ - Answer length   │  - Calculate confidence score
           │ - Uncertainty     │
           │ - Context match   │
           └────────┬──────────┘
                    │
                    │ Decision Point 2: confidence > 0.6?
                    │
             ┌──────┴──────┐
             │             │
             ▼             ▼
        ┌────────┐    ┌─────────┐
        │  YES   │    │   NO    │
        │        │    │         │
        ▼        │    ▼         │
    ┌────┐      │  ┌─────┴─────────────┐
    │END │      │  │ fallback_response │
    │    │      │  │                   │
    │    │      │  │ Enhance answer:   │
    │    │      │  │ - Add disclaimer  │
    │    │      │  │ - Suggest rephrase│
    │    │      │  │ - Offer help      │
    └────┘      │  │                   │
                │  └──────────┬────────┘
                │             │
                │             ▼
                │         ┌───────┐
                └────────►│  END  │
                          └───────┘
```

---

## Workflow Comparison

### Use Case Pattern (Simple)
```
┌──────────┐     ┌──────────┐     ┌──────────┐
│  Embed   │────►│  Search  │────►│ Generate │────► Response
└──────────┘     └──────────┘     └──────────┘

Pros:
✓ Simple and direct
✓ Easy to understand
✓ Less overhead
✓ Good for linear flows

Cons:
✗ No state management
✗ Hard to add branching
✗ No automatic observability
✗ Manual error handling
```

### LangGraph Pattern (Advanced)
```
                    ┌─────────┐
                    │ Node 1  │
                    └────┬────┘
                         │
                    ┌────▼────┐
              ┌────►│ Node 2  │
              │     └────┬────┘
         ┌────┴────┐     │
    ────►│  Router │     │
         └────┬────┘     │
              │     ┌────▼────┐
              └────►│ Node 3  │────►
                    └─────────┘

Pros:
✓ State management
✓ Conditional routing
✓ Built-in observability
✓ Complex workflows
✓ Multi-agent ready

Cons:
✗ More complex setup
✗ Steeper learning curve
✗ Additional dependency
```

---

## State Flow Example

### Conversational Workflow State Evolution

**Initial State:**
```python
{
    "conversation_id": "abc-123",
    "query": "According to the docs, what is RAG?",
    "conversation_history": [],
    "search_results": None,
    "needs_retrieval": False,
    "answer": "",
    "confidence_score": 0.0,
    "metadata": {}
}
```

**After classify_query:**
```python
{
    "conversation_id": "abc-123",
    "query": "According to the docs, what is RAG?",
    "conversation_history": [],
    "search_results": None,
    "needs_retrieval": True,  # ← Changed
    "answer": "",
    "confidence_score": 0.0,
    "metadata": {
        "classification": "retrieval"  # ← Added
    }
}
```

**After retrieve:**
```python
{
    "conversation_id": "abc-123",
    "query": "According to the docs, what is RAG?",
    "conversation_history": [],
    "search_results": [  # ← Added
        SearchResult(chunk_id="...", content="RAG is...", score=0.95),
        SearchResult(chunk_id="...", content="It combines...", score=0.89),
    ],
    "needs_retrieval": True,
    "answer": "",
    "confidence_score": 0.0,
    "metadata": {
        "classification": "retrieval",
        "num_results": 2  # ← Added
    }
}
```

**After generate_with_context:**
```python
{
    "conversation_id": "abc-123",
    "query": "According to the docs, what is RAG?",
    "conversation_history": [],
    "search_results": [...],
    "needs_retrieval": True,
    "answer": "RAG stands for Retrieval-Augmented Generation...",  # ← Changed
    "confidence_score": 0.0,
    "metadata": {
        "classification": "retrieval",
        "num_results": 2,
        "generation_type": "with_context"  # ← Added
    }
}
```

**After check_confidence:**
```python
{
    "conversation_id": "abc-123",
    "query": "According to the docs, what is RAG?",
    "conversation_history": [],
    "search_results": [...],
    "needs_retrieval": True,
    "answer": "RAG stands for Retrieval-Augmented Generation...",
    "confidence_score": 0.9,  # ← Changed
    "metadata": {
        "classification": "retrieval",
        "num_results": 2,
        "generation_type": "with_context",
        "confidence": 0.9  # ← Added
    }
}
```

**Final Response:**
```json
{
    "answer": "RAG stands for Retrieval-Augmented Generation...",
    "sources": [...],
    "conversation_id": "abc-123",
    "metadata": {
        "workflow_type": "langgraph_conversation",
        "classification": "retrieval",
        "num_results": 2,
        "generation_type": "with_context",
        "confidence": 0.9,
        "confidence_score": 0.9,
        "needs_retrieval": true
    }
}
```

---

## Conditional Edge Decision Trees

### Router 1: should_retrieve

```
classify_query node completes
│
▼
Read state["needs_retrieval"]
│
├─ True  ──► Go to "retrieve" node
│
└─ False ──► Go to "generate_conversational" node
```

**Decision Logic:**
```python
def _should_retrieve(state):
    # Check for retrieval keywords
    keywords = ["document", "according to", "in the", "based on"]
    has_keywords = any(kw in state["query"].lower() for kw in keywords)
    
    # Check conversation history
    has_context = check_conversation_history(state)
    
    state["needs_retrieval"] = has_keywords or has_context
    return "retrieve" if state["needs_retrieval"] else "conversational"
```

### Router 2: is_confident

```
check_confidence node completes
│
▼
Read state["confidence_score"]
│
├─ > 0.6 ──► Go to END (return answer)
│
└─ ≤ 0.6 ──► Go to "fallback_response" node
```

**Decision Logic:**
```python
def _is_confident(state):
    # Check for uncertainty phrases
    uncertain = ["i don't know", "i'm not sure", "unclear"]
    has_uncertainty = any(phrase in state["answer"].lower() for phrase in uncertain)
    
    # Check answer length
    is_too_short = len(state["answer"].split()) < 10
    
    # Calculate confidence
    if has_uncertainty or is_too_short:
        state["confidence_score"] = 0.3
    else:
        state["confidence_score"] = 0.9
    
    return "confident" if state["confidence_score"] > 0.6 else "uncertain"
```

---

## Example Execution Traces

### Trace 1: Retrieval Path (High Confidence)

```
1. START
2. classify_query        [0.15s] → needs_retrieval = True
3. retrieve             [0.42s] → found 5 documents
4. generate_with_context [1.23s] → created answer
5. check_confidence      [0.05s] → confidence = 0.9
6. END                   [0.00s] → return response

Total: 1.85s
Path: classify → retrieve → generate_ctx → check → END
```

### Trace 2: Conversational Path (Fallback Applied)

```
1. START
2. classify_query          [0.12s] → needs_retrieval = False
3. generate_conversational [0.98s] → created answer
4. check_confidence        [0.04s] → confidence = 0.4
5. fallback_response       [0.02s] → enhanced answer
6. END                     [0.00s] → return response

Total: 1.16s
Path: classify → generate_conv → check → fallback → END
```

### Trace 3: Context-Dependent Follow-up

```
1. START
2. classify_query        [0.14s] → needs_retrieval = True (from history)
3. retrieve             [0.38s] → found 4 documents
4. generate_with_context [1.15s] → created answer
5. check_confidence      [0.05s] → confidence = 0.85
6. END                   [0.00s] → return response

Total: 1.72s
Path: classify → retrieve → generate_ctx → check → END
Note: Classification detected context from previous turn
```

---

## Legend

```
┌─────┐
│ Box │  = Node (processing step)
└─────┘

   │
   ▼    = Sequential edge (always follows this path)

   ┌───┐
─┬─┤   │  = Conditional edge (router decides path)
 └─┤   │
   └───┘

   END  = Workflow completion (return to caller)
```

---

For more details, see `docs/LANGGRAPH_EXAMPLES.md`
