"""Document management endpoints."""
import logging
from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from ....application.dtos import DocumentResponse
from ....application.use_cases import DeleteDocumentUseCase, IngestDocumentUseCase
from ....infrastructure.database import PostgresDocumentRepository, get_db

router = APIRouter(prefix="/documents", tags=["documents"])
logger = logging.getLogger(__name__)


@router.post("/ingest", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
async def ingest_document(
    content: str = Form(..., description="Document content"),
    source: str = Form(..., description="Document source"),
    metadata: str = Form("{}", description="JSON metadata"),
    session: AsyncSession = Depends(get_db),
) -> DocumentResponse:
    """Ingest a new document into the RAG system."""
    from ....api.v1.dependencies import get_ingest_use_case
    import json
    
    try:
        metadata_dict = json.loads(metadata) if metadata else {}
    except json.JSONDecodeError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid JSON in metadata field",
        )
    
    use_case = await get_ingest_use_case(session)
    
    try:
        document = await use_case.execute(
            content=content,
            source=source,
            metadata=metadata_dict,
        )
        return DocumentResponse.model_validate(document)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.post("/ingest/file", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
async def ingest_file(
    file: UploadFile = File(...),
    metadata: str = Form("{}", description="JSON metadata"),
    session: AsyncSession = Depends(get_db),
) -> DocumentResponse:
    """Ingest a file into the RAG system."""
    from ....api.v1.dependencies import get_ingest_use_case
    import json
    
    try:
        metadata_dict = json.loads(metadata) if metadata else {}
    except json.JSONDecodeError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid JSON in metadata field",
        )
    
    # Read file content
    try:
        content = await file.read()
        content_text = content.decode("utf-8")
    except UnicodeDecodeError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File must be UTF-8 encoded text",
        )
    
    use_case = await get_ingest_use_case(session)
    
    try:
        document = await use_case.execute(
            content=content_text,
            source=file.filename or "uploaded_file",
            metadata=metadata_dict,
        )
        return DocumentResponse.model_validate(document)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.get("/{document_id}", response_model=DocumentResponse)
async def get_document(
    document_id: UUID,
    session: AsyncSession = Depends(get_db),
) -> DocumentResponse:
    """Get a document by ID."""
    document_repo = PostgresDocumentRepository(session)
    document = await document_repo.get_by_id(document_id)
    
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Document {document_id} not found",
        )
    
    return DocumentResponse.model_validate(document)


@router.get("/", response_model=List[DocumentResponse])
async def list_documents(
    skip: int = 0,
    limit: int = 100,
    session: AsyncSession = Depends(get_db),
) -> List[DocumentResponse]:
    """List all documents with pagination."""
    document_repo = PostgresDocumentRepository(session)
    documents = await document_repo.get_all(skip=skip, limit=limit)
    
    return [DocumentResponse.model_validate(doc) for doc in documents]


@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_document(
    document_id: UUID,
    session: AsyncSession = Depends(get_db),
) -> None:
    """Delete a document and its chunks."""
    from ....api.v1.dependencies import get_delete_use_case
    
    use_case = await get_delete_use_case(session)
    
    try:
        await use_case.execute(document_id)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )
