# RAG System

A production-ready Retrieval-Augmented Generation (RAG) system built with FastAPI, LangChain, LangGraph, and LangSmith.

## Features

- 🚀 **FastAPI** - High-performance async REST API
- 🔗 **LangChain** - LLM orchestration and document processing
- 📊 **LangGraph** - Complex workflow orchestration with state management
- 📈 **LangSmith** - LLM observability and monitoring
- 🧠 **OpenAI** - GPT-4 for generation and embeddings
- 🌲 **Pinecone** - Vector database for semantic search
- 🐘 **PostgreSQL** - Relational database for metadata and history
- 🏗️ **SOLID Principles** - Clean architecture with dependency injection
- 🔒 **Security** - JWT authentication and API key management
- 🐳 **Docker** - Containerized deployment

## Architecture

The project follows a clean architecture pattern with clear separation of concerns:

```
src/
├── domain/          # Business entities and interfaces (framework-agnostic)
├── application/     # Use cases and business logic
├── infrastructure/  # External service implementations (DB, APIs, etc.)
├── api/            # FastAPI routes and dependencies
└── core/           # Configuration and shared utilities
```

### Key Design Patterns

- **Dependency Inversion**: Interfaces in domain, implementations in infrastructure
- **Repository Pattern**: Abstract data access layer
- **Service Layer**: Encapsulate business logic
- **Factory Pattern**: Object creation and configuration
- **Strategy Pattern**: Pluggable embedding and LLM providers

## Prerequisites

- Python 3.11+
- PostgreSQL 14+
- Pinecone account
- OpenAI API key
- (Optional) LangSmith account for monitoring

## Setup

1. **Clone the repository**
```bash
git clone <repository-url>
cd rag-system
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure environment variables**
```bash
cp .env.example .env
# Edit .env with your actual credentials
```

5. **Run database migrations**
```bash
alembic upgrade head
```

6. **Start the application**
```bash
uvicorn src.main:app --reload
```

The API will be available at `http://localhost:8000`

## Usage

### API Documentation

Once the server is running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

### Example: Ingest Documents

```bash
curl -X POST "http://localhost:8000/api/v1/documents/ingest" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@document.pdf" \
  -F "metadata={\"source\":\"manual\",\"category\":\"technical\"}"
```

### Example: Query the RAG System

**Basic Query (Use Case Pattern)**
```bash
curl -X POST "http://localhost:8000/api/v1/chat/query" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What are the main features?",
    "conversation_id": "optional-uuid",
    "top_k": 5
  }'
```

**Query with LangGraph Workflow**
```bash
curl -X POST "http://localhost:8000/api/v1/chat/query-langgraph" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What are the main features?",
    "top_k": 5
  }'
```

**Advanced Conversational Query with LangGraph**
```bash
curl -X POST "http://localhost:8000/api/v1/chat/conversation-langgraph" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Tell me more about that",
    "conversation_id": "550e8400-e29b-41d4-a716-446655440000",
    "top_k": 5
  }'
```

### Example: Stream Response

```bash
curl -X POST "http://localhost:8000/api/v1/chat/stream" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Explain the architecture"
  }'
```

### LangGraph Workflows

The system includes **two LangGraph workflow examples**:

1. **Basic RAG Workflow** (`/query-langgraph`): 4-node linear pipeline
   - `embed_query → retrieve → rerank → generate`
   - Demonstrates state management and sequential processing
   
2. **Conversational Workflow** (`/conversation-langgraph`): Advanced conditional routing
   - Query classification (retrieval vs conversational)
   - Confidence checking with fallback handling
   - Multi-turn conversation support
   - Demonstrates conditional edges and branching logic

See `docs/LANGGRAPH_EXAMPLES.md` for detailed documentation and examples.

## Project Structure

```
rag-system/
├── src/
│   ├── domain/
│   │   ├── entities/          # Core business entities
│   │   ├── repositories/      # Repository interfaces
│   │   ├── services/          # Domain service interfaces
│   │   └── value_objects/     # Value objects
│   ├── application/
│   │   ├── use_cases/         # Business logic orchestration
│   │   ├── services/          # Application services
│   │   └── dtos/              # Data transfer objects
│   ├── infrastructure/
│   │   ├── database/          # PostgreSQL repositories
│   │   ├── vector_store/      # Pinecone implementation
│   │   ├── llm/               # OpenAI implementation
│   │   └── embedding/         # Embedding service
│   ├── api/
│   │   ├── v1/
│   │   │   ├── endpoints/     # API routes
│   │   │   └── dependencies/  # FastAPI dependencies
│   │   ├── middleware/        # Custom middleware
│   │   └── exceptions/        # Exception handlers
│   ├── core/
│   │   ├── config.py          # Configuration management
│   │   ├── security.py        # Authentication/authorization
│   │   └── logging.py         # Logging configuration
│   └── main.py                # Application entry point
├── alembic/                   # Database migrations
├── tests/                     # Test suite
├── docker/                    # Docker configurations
├── docs/                      # Additional documentation
├── requirements.txt           # Python dependencies
├── pyproject.toml            # Project metadata
├── docker-compose.yml        # Local development setup
└── Dockerfile                # Production container
```

## Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src --cov-report=html

# Run specific test file
pytest tests/test_use_cases.py
```

## Deployment

### Using Docker

```bash
# Build the image
docker build -t rag-system:latest .

# Run with docker-compose
docker-compose up -d
```

### Environment Variables

See `.env.example` for all required and optional configuration options.

## Development

### Code Quality

```bash
# Format code
black src/
isort src/

# Type checking
mypy src/

# Linting
ruff check src/
```

### Database Migrations

```bash
# Create new migration
alembic revision --autogenerate -m "Description"

# Apply migrations
alembic upgrade head

# Rollback
alembic downgrade -1
```

## Monitoring

With LangSmith enabled, all LLM interactions are automatically traced and logged. Access your dashboard at:
https://smith.langchain.com

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

MIT License - see LICENSE file for details

## Acknowledgments

- LangChain for LLM orchestration
- FastAPI for the excellent web framework
- Pinecone for vector search capabilities
- OpenAI for language models
