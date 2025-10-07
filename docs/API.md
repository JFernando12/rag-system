# API Documentation

## Base URL

```
http://localhost:8000
```

## Authentication

Currently, the API does not require authentication. In production, implement JWT-based authentication using the security module.

## Endpoints

### Health Check

**GET** `/health`

Check if the API is running.

**Response:**
```json
{
  "status": "healthy",
  "service": "RAG System"
}
```

---

### Document Management

#### Ingest Document

**POST** `/api/v1/documents/ingest`

Ingest a document into the RAG system.

**Request Body (Form Data):**
- `content` (string, required): Document text content
- `source` (string, required): Document source identifier
- `metadata` (string, optional): JSON string with additional metadata

**Example:**
```bash
curl -X POST "http://localhost:8000/api/v1/documents/ingest" \
  -F "content=Machine learning is a subset of artificial intelligence..." \
  -F "source=ml_intro.txt" \
  -F 'metadata={"category":"AI","author":"John Doe"}'
```

**Response (201 Created):**
```json
{
  "id": "123e4567-e89b-12d3-a456-426614174000",
  "source": "ml_intro.txt",
  "metadata": {
    "category": "AI",
    "author": "John Doe"
  },
  "created_at": "2024-01-15T10:30:00Z",
  "updated_at": "2024-01-15T10:30:00Z"
}
```

---

#### Ingest File

**POST** `/api/v1/documents/ingest/file`

Upload and ingest a file.

**Request Body (Form Data):**
- `file` (file, required): Text file to upload
- `metadata` (string, optional): JSON string with metadata

**Example:**
```bash
curl -X POST "http://localhost:8000/api/v1/documents/ingest/file" \
  -F "file=@document.txt" \
  -F 'metadata={"category":"technical"}'
```

---

#### Get Document

**GET** `/api/v1/documents/{document_id}`

Retrieve a document by ID.

**Example:**
```bash
curl "http://localhost:8000/api/v1/documents/123e4567-e89b-12d3-a456-426614174000"
```

---

#### List Documents

**GET** `/api/v1/documents/`

List all documents with pagination.

**Query Parameters:**
- `skip` (int, default: 0): Number of documents to skip
- `limit` (int, default: 100): Maximum documents to return

**Example:**
```bash
curl "http://localhost:8000/api/v1/documents/?skip=0&limit=10"
```

---

#### Delete Document

**DELETE** `/api/v1/documents/{document_id}`

Delete a document and all its chunks.

**Example:**
```bash
curl -X DELETE "http://localhost:8000/api/v1/documents/123e4567-e89b-12d3-a456-426614174000"
```

---

### Chat & Queries

#### Query RAG System

**POST** `/api/v1/chat/query`

Ask a question to the RAG system.

**Request Body (JSON):**
```json
{
  "query": "What is machine learning?",
  "conversation_id": "optional-uuid",
  "top_k": 5,
  "temperature": 0.7,
  "max_tokens": 1000
}
```

**Example:**
```bash
curl -X POST "http://localhost:8000/api/v1/chat/query" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What is machine learning?",
    "top_k": 5,
    "temperature": 0.7,
    "max_tokens": 1000
  }'
```

**Response (200 OK):**
```json
{
  "answer": "Machine learning is a subset of artificial intelligence...",
  "sources": [
    {
      "chunk_id": "chunk-uuid",
      "document_id": "doc-uuid",
      "content": "Machine learning is...",
      "score": 0.95,
      "source": "ml_intro.txt"
    }
  ],
  "conversation_id": null,
  "metadata": {
    "num_sources": 5,
    "temperature": 0.7
  }
}
```

---

#### Stream Query Response

**POST** `/api/v1/chat/stream`

Get a streaming response from the RAG system.

**Request Body:** Same as `/api/v1/chat/query`

**Example:**
```bash
curl -X POST "http://localhost:8000/api/v1/chat/stream" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Explain neural networks",
    "top_k": 3
  }' \
  --no-buffer
```

**Response:** Text stream (Server-Sent Events)

---

### Conversations

#### Create Conversation

**POST** `/api/v1/conversations/`

Create a new conversation.

**Query Parameters:**
- `user_id` (string, optional): User identifier
- `title` (string, optional): Conversation title

**Example:**
```bash
curl -X POST "http://localhost:8000/api/v1/conversations/?user_id=user123&title=ML%20Discussion"
```

**Response (201 Created):**
```json
{
  "id": "conv-uuid",
  "title": "ML Discussion",
  "user_id": "user123",
  "created_at": "2024-01-15T10:30:00Z",
  "updated_at": "2024-01-15T10:30:00Z",
  "message_count": 0
}
```

---

#### Get Conversation

**GET** `/api/v1/conversations/{conversation_id}`

Retrieve a conversation by ID.

**Example:**
```bash
curl "http://localhost:8000/api/v1/conversations/conv-uuid"
```

---

#### Get Conversation Messages

**GET** `/api/v1/conversations/{conversation_id}/messages`

Get all messages in a conversation.

**Query Parameters:**
- `limit` (int, default: 50): Maximum messages to return

**Example:**
```bash
curl "http://localhost:8000/api/v1/conversations/conv-uuid/messages?limit=20"
```

**Response:**
```json
[
  {
    "id": "msg-uuid",
    "conversation_id": "conv-uuid",
    "role": "user",
    "content": "What is machine learning?",
    "sources": [],
    "created_at": "2024-01-15T10:30:00Z"
  },
  {
    "id": "msg-uuid-2",
    "conversation_id": "conv-uuid",
    "role": "assistant",
    "content": "Machine learning is...",
    "sources": ["doc-uuid-1", "doc-uuid-2"],
    "created_at": "2024-01-15T10:30:15Z"
  }
]
```

---

#### Get User Conversations

**GET** `/api/v1/conversations/user/{user_id}`

Get all conversations for a user.

**Query Parameters:**
- `skip` (int, default: 0): Number to skip
- `limit` (int, default: 100): Maximum to return

**Example:**
```bash
curl "http://localhost:8000/api/v1/conversations/user/user123?skip=0&limit=10"
```

---

#### Delete Conversation

**DELETE** `/api/v1/conversations/{conversation_id}`

Delete a conversation and all its messages.

**Example:**
```bash
curl -X DELETE "http://localhost:8000/api/v1/conversations/conv-uuid"
```

---

## Error Responses

### 400 Bad Request
```json
{
  "detail": "Invalid request parameters",
  "message": "Validation error"
}
```

### 404 Not Found
```json
{
  "detail": "Resource not found"
}
```

### 422 Unprocessable Entity
```json
{
  "detail": [
    {
      "loc": ["body", "query"],
      "msg": "field required",
      "type": "value_error.missing"
    }
  ],
  "message": "Validation error"
}
```

### 500 Internal Server Error
```json
{
  "detail": "Internal server error",
  "message": "Error details..."
}
```

---

## Python Client Example

```python
import requests

BASE_URL = "http://localhost:8000"

# 1. Ingest a document
response = requests.post(
    f"{BASE_URL}/api/v1/documents/ingest",
    data={
        "content": "Your document content here...",
        "source": "example.txt",
        "metadata": '{"category": "example"}'
    }
)
document = response.json()
print(f"Document ID: {document['id']}")

# 2. Create a conversation
response = requests.post(
    f"{BASE_URL}/api/v1/conversations/",
    params={"user_id": "user123", "title": "My Chat"}
)
conversation = response.json()
conversation_id = conversation['id']

# 3. Query the RAG system
response = requests.post(
    f"{BASE_URL}/api/v1/chat/query",
    json={
        "query": "What is this document about?",
        "conversation_id": conversation_id,
        "top_k": 5,
        "temperature": 0.7
    }
)
result = response.json()
print(f"Answer: {result['answer']}")
print(f"Sources: {len(result['sources'])}")

# 4. Get conversation messages
response = requests.get(
    f"{BASE_URL}/api/v1/conversations/{conversation_id}/messages"
)
messages = response.json()
for msg in messages:
    print(f"{msg['role']}: {msg['content']}")
```

---

## Interactive Documentation

Once the server is running, visit:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

These provide interactive API documentation where you can test endpoints directly.
