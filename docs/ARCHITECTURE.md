# Architecture Documentation

## Overview

This RAG (Retrieval-Augmented Generation) system is built following **Clean Architecture** principles with clear separation of concerns and SOLID design patterns.

## Architecture Layers

```
┌─────────────────────────────────────────────────────────┐
│                     API Layer (FastAPI)                  │
│  - REST Endpoints                                        │
│  - Request/Response Models                               │
│  - Middleware & Exception Handlers                       │
└────────────────┬────────────────────────────────────────┘
                 │
┌────────────────▼────────────────────────────────────────┐
│              Application Layer                           │
│  - Use Cases (Business Logic)                           │
│  - DTOs (Data Transfer Objects)                         │
│  - Service Orchestration                                │
└────────────────┬────────────────────────────────────────┘
                 │
┌────────────────▼────────────────────────────────────────┐
│               Domain Layer                               │
│  - Entities (Document, Chunk, Conversation, Message)    │
│  - Value Objects (Query, SearchResult, Embedding)       │
│  - Repository Interfaces                                │
│  - Service Interfaces                                   │
└────────────────┬────────────────────────────────────────┘
                 │
┌────────────────▼────────────────────────────────────────┐
│            Infrastructure Layer                          │
│  - Database Implementations (PostgreSQL)                │
│  - Vector Store (Pinecone)                              │
│  - LLM Service (OpenAI)                                 │
│  - Embedding Service (OpenAI)                           │
│  - Text Splitter (LangChain)                            │
└─────────────────────────────────────────────────────────┘
```

## Design Patterns

### 1. Repository Pattern
- Abstract data access through interfaces
- Implementations in infrastructure layer
- Easy to swap databases or add caching

### 2. Dependency Injection
- Services injected through FastAPI dependencies
- Loose coupling between layers
- Easy testing with mocks

### 3. Use Case Pattern
- Each business operation is a separate use case
- Clear single responsibility
- Testable business logic

### 4. Factory Pattern
- Service creation in dependency injection
- Singleton pattern for expensive resources

### 5. Strategy Pattern
- Pluggable LLM providers
- Swappable embedding services
- Different text splitters

## SOLID Principles

### Single Responsibility Principle (SRP)
- Each class has one reason to change
- Entities focus on business data
- Repositories focus on data access
- Services focus on external integrations

### Open/Closed Principle (OCP)
- Open for extension through interfaces
- Closed for modification in domain layer
- New providers can be added without changing core logic

### Liskov Substitution Principle (LSP)
- All repository implementations are interchangeable
- Service implementations follow contracts

### Interface Segregation Principle (ISP)
- Small, focused interfaces
- Clients depend only on what they need

### Dependency Inversion Principle (DIP)
- High-level modules don't depend on low-level modules
- Both depend on abstractions (interfaces)
- Infrastructure implements domain interfaces

## Data Flow

### Document Ingestion Flow

```
1. API Request (FastAPI endpoint)
   ↓
2. Use Case (IngestDocumentUseCase)
   ↓
3. Create Domain Entity (Document)
   ↓
4. Save to PostgreSQL (DocumentRepository)
   ↓
5. Split into Chunks (TextSplitterService)
   ↓
6. Generate Embeddings (EmbeddingService)
   ↓
7. Store Vectors (VectorStoreRepository - Pinecone)
   ↓
8. Return Document Entity
```

### Query Flow (RAG)

```
1. API Request (query text)
   ↓
2. Use Case (QueryRAGUseCase)
   ↓
3. Generate Query Embedding (EmbeddingService)
   ↓
4. Search Vectors (VectorStoreRepository - Pinecone)
   ↓
5. Retrieve Top-K Chunks
   ↓
6. Build Context from Chunks
   ↓
7. Generate Response (LLMService with context)
   ↓
8. Save to Conversation (if provided)
   ↓
9. Return RAGResponse with sources
```

## Component Responsibilities

### Domain Layer

**Entities:**
- `Document`: Represents a document with content and metadata
- `Chunk`: Represents a split portion of a document
- `Conversation`: Represents a chat session
- `Message`: Represents a single message in a conversation

**Value Objects:**
- `Query`: Immutable query parameters
- `SearchResult`: Immutable search result from vector store
- `Embedding`: Immutable vector embedding
- `RAGResponse`: Immutable response with answer and sources

**Interfaces:**
- Repository interfaces define data access contracts
- Service interfaces define external service contracts

### Infrastructure Layer

**Database:**
- PostgreSQL for structured data
- SQLAlchemy ORM with async support
- Alembic for migrations

**Vector Store:**
- Pinecone for semantic search
- Stores document chunk embeddings
- Fast similarity search

**LLM Service:**
- OpenAI GPT-4 for generation
- Streaming support
- Context-aware responses

**Embedding Service:**
- OpenAI text-embedding-3-large
- 3072 dimensions
- Batch processing support

### Application Layer

**Use Cases:**
- `IngestDocumentUseCase`: Document ingestion pipeline
- `QueryRAGUseCase`: RAG query processing
- `DeleteDocumentUseCase`: Document deletion
- `CreateConversationUseCase`: Conversation management

### API Layer

**Endpoints:**
- `/documents/*`: Document management
- `/chat/*`: Query and streaming
- `/conversations/*`: Conversation management
- `/health`: Health check

**Middleware:**
- CORS for cross-origin requests
- Logging for request/response tracking
- Error handling

## Technology Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| Web Framework | FastAPI | High-performance async API |
| Database | PostgreSQL | Structured data storage |
| Vector Store | Pinecone | Semantic search |
| LLM | OpenAI GPT-4 | Text generation |
| Embeddings | OpenAI Ada | Vector embeddings |
| Orchestration | LangChain/LangGraph | LLM workflow management |
| ORM | SQLAlchemy | Database abstraction |
| Migrations | Alembic | Schema versioning |
| Validation | Pydantic | Data validation |
| Testing | Pytest | Unit/integration tests |
| Monitoring | LangSmith | LLM observability |

## Scalability Considerations

### Horizontal Scaling
- Stateless API design
- Database connection pooling
- Shared Pinecone index

### Performance Optimization
- Async/await throughout
- Batch processing for embeddings
- Connection pooling
- Caching strategies (future)

### High Availability
- Health checks for monitoring
- Graceful shutdown
- Database migrations with zero downtime
- Vector store redundancy

## Security Best Practices

1. **Environment Variables**: Secrets in `.env` file
2. **Input Validation**: Pydantic models
3. **SQL Injection**: SQLAlchemy ORM
4. **API Rate Limiting**: (To be implemented)
5. **Authentication**: JWT-ready (security module)
6. **CORS**: Configurable origins

## Monitoring & Observability

1. **Application Logs**: Structured logging
2. **LangSmith**: LLM call tracing
3. **Health Endpoints**: `/health` for uptime monitoring
4. **Database Metrics**: Connection pool monitoring
5. **Request Timing**: Custom middleware

## Future Enhancements

1. **Caching Layer**: Redis for frequently accessed data
2. **Rate Limiting**: Protect against abuse
3. **Authentication**: Full JWT implementation
4. **Multi-tenancy**: User isolation
5. **Advanced RAG**: Query rewriting, hybrid search
6. **Feedback Loop**: User ratings for responses
7. **Analytics**: Usage statistics and insights
