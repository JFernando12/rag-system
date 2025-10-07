# Setup Guide

## Prerequisites

- Python 3.11+
- PostgreSQL 14+
- Pinecone account
- OpenAI API key
- (Optional) LangSmith account for monitoring
- (Optional) Docker & Docker Compose

## Quick Start

### 1. Clone and Setup

```bash
cd rag-system
```

### 2. Create Virtual Environment

```bash
# Windows PowerShell
python -m venv venv
.\venv\Scripts\Activate.ps1

# Or using conda
conda create -n rag-system python=3.11
conda activate rag-system
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment

```bash
# Copy example environment file
cp .env.example .env

# Edit .env with your credentials
# You'll need:
# - OPENAI_API_KEY
# - PINECONE_API_KEY
# - PINECONE_ENVIRONMENT
# - POSTGRES credentials
# - SECRET_KEY (generate with: openssl rand -hex 32)
```

### 5. Setup Database

#### Option A: Local PostgreSQL

Install PostgreSQL and create database:

```bash
# Windows (with PostgreSQL installed)
createdb rag_system

# Or using psql
psql -U postgres
CREATE DATABASE rag_system;
\q
```

#### Option B: Docker PostgreSQL

```bash
docker run --name rag_postgres \
  -e POSTGRES_DB=rag_system \
  -e POSTGRES_USER=postgres \
  -e POSTGRES_PASSWORD=postgres \
  -p 5432:5432 \
  -d postgres:16-alpine
```

### 6. Run Migrations

```bash
alembic upgrade head
```

### 7. Start the Application

```bash
# Development mode with auto-reload
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000

# Or using Python
python -m src.main
```

The API will be available at `http://localhost:8000`

### 8. Access Documentation

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Docker Setup

### Development with Docker Compose

```bash
# Build and start all services
docker-compose -f docker-compose.dev.yml up --build

# Run in background
docker-compose -f docker-compose.dev.yml up -d

# View logs
docker-compose -f docker-compose.dev.yml logs -f api

# Stop services
docker-compose -f docker-compose.dev.yml down
```

### Production with Docker Compose

```bash
# Make sure .env file is configured
cp .env.example .env
# Edit .env with production values

# Build and start
docker-compose up -d

# Include pgAdmin for database management
docker-compose --profile admin up -d

# View logs
docker-compose logs -f api

# Stop services
docker-compose down
```

## Pinecone Setup

1. Create account at https://www.pinecone.io/
2. Create a new index:
   - Name: `rag-documents` (or your choice)
   - Dimensions: `3072` (for text-embedding-3-large)
   - Metric: `cosine`
   - Environment: Select your region (e.g., `us-east-1`)
3. Copy API key and environment to `.env`

## OpenAI Setup

1. Create account at https://platform.openai.com/
2. Generate API key
3. Add to `.env` file
4. Ensure you have billing setup for API usage

## LangSmith Setup (Optional)

1. Create account at https://smith.langchain.com/
2. Create a new project
3. Get API key
4. Configure in `.env`:
```bash
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=your_key_here
LANGCHAIN_PROJECT=rag-system
```

## Environment Variables

### Required

```bash
# OpenAI
OPENAI_API_KEY=sk-...

# Pinecone
PINECONE_API_KEY=...
PINECONE_ENVIRONMENT=us-east-1
PINECONE_INDEX_NAME=rag-documents

# PostgreSQL
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=rag_system
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres

# Security
SECRET_KEY=generate_with_openssl_rand_hex_32
```

### Optional

```bash
# Application
DEBUG=false
LOG_LEVEL=INFO
APP_HOST=0.0.0.0
APP_PORT=8000

# LangSmith
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=...
LANGCHAIN_PROJECT=rag-system

# RAG Configuration
CHUNK_SIZE=1000
CHUNK_OVERLAP=200
TOP_K_RESULTS=5
TEMPERATURE=0.7
MAX_TOKENS=1000
```

## Database Migrations

### Create New Migration

```bash
# Auto-generate migration from model changes
alembic revision --autogenerate -m "Description of change"

# Review the generated file in alembic/versions/
# Then apply it:
alembic upgrade head
```

### Rollback Migration

```bash
# Rollback one migration
alembic downgrade -1

# Rollback to specific revision
alembic downgrade <revision_id>

# Rollback all migrations
alembic downgrade base
```

### View Migration Status

```bash
alembic current  # Show current revision
alembic history  # Show migration history
alembic heads    # Show latest revision
```

## Development Workflow

### 1. Code Quality

```bash
# Format code
black src/
isort src/

# Type checking
mypy src/

# Linting
ruff check src/
```

### 2. Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src --cov-report=html

# Run specific test file
pytest tests/test_documents.py

# Run with verbose output
pytest -v
```

### 3. Using Makefile (Linux/Mac)

```bash
# See all available commands
make help

# Install dependencies
make install

# Run development server
make dev

# Run tests
make test

# Format code
make format

# Docker commands
make docker-build
make docker-up
make docker-logs
make docker-down

# Database commands
make migrate
make migrate-create
make db-reset
```

## Common Issues & Solutions

### Issue: "Module not found"
**Solution:** Make sure virtual environment is activated and dependencies installed

```bash
pip install -r requirements.txt
```

### Issue: "Database connection failed"
**Solution:** Check PostgreSQL is running and credentials are correct

```bash
# Test connection
psql -h localhost -U postgres -d rag_system

# If using Docker
docker ps  # Check if postgres container is running
```

### Issue: "Pinecone index not found"
**Solution:** Create the index in Pinecone dashboard with correct dimensions (3072)

### Issue: "OpenAI API error"
**Solution:** Check API key is valid and you have credits available

### Issue: "Port 8000 already in use"
**Solution:** Change port in `.env` or kill process using the port

```bash
# Windows PowerShell
Get-Process -Id (Get-NetTCPConnection -LocalPort 8000).OwningProcess | Stop-Process

# Or use different port
APP_PORT=8001
```

## Verification Steps

After setup, verify everything works:

```bash
# 1. Check health endpoint
curl http://localhost:8000/health

# 2. Ingest a test document
curl -X POST "http://localhost:8000/api/v1/documents/ingest" \
  -F "content=Test document about AI" \
  -F "source=test.txt"

# 3. Query the system
curl -X POST "http://localhost:8000/api/v1/chat/query" \
  -H "Content-Type: application/json" \
  -d '{"query": "What is AI?", "top_k": 3}'

# 4. Check interactive docs
# Visit http://localhost:8000/docs
```

## Next Steps

1. Review API documentation: `docs/API.md`
2. Understand architecture: `docs/ARCHITECTURE.md`
3. Try example queries in Swagger UI
4. Implement authentication if needed
5. Set up monitoring and logging
6. Configure rate limiting for production
7. Set up CI/CD pipeline

## Production Deployment

### Considerations

1. **Use production database** with backups
2. **Set DEBUG=false** in environment
3. **Use strong SECRET_KEY**
4. **Configure CORS** for specific origins
5. **Set up SSL/TLS** (HTTPS)
6. **Use process manager** (systemd, supervisord)
7. **Configure logging** to files
8. **Set up monitoring** (Prometheus, Grafana)
9. **Implement rate limiting**
10. **Regular backups** of PostgreSQL

### Environment Setup

```bash
# Production .env
DEBUG=false
LOG_LEVEL=WARNING
SECRET_KEY=<strong-random-key>
POSTGRES_PASSWORD=<strong-password>
# ... other production values
```

### Using Systemd (Linux)

Create `/etc/systemd/system/rag-system.service`:

```ini
[Unit]
Description=RAG System API
After=network.target postgresql.service

[Service]
Type=simple
User=rag
WorkingDirectory=/opt/rag-system
Environment="PATH=/opt/rag-system/venv/bin"
ExecStart=/opt/rag-system/venv/bin/uvicorn src.main:app --host 0.0.0.0 --port 8000 --workers 4
Restart=always

[Install]
WantedBy=multi-user.target
```

Then:
```bash
sudo systemctl daemon-reload
sudo systemctl enable rag-system
sudo systemctl start rag-system
```

## Support

For issues or questions:
1. Check existing documentation
2. Review error logs
3. Check GitHub issues (if applicable)
4. Contact development team
