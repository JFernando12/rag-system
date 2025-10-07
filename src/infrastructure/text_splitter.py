"""LangChain text splitter implementation."""
from typing import List

from langchain.text_splitter import RecursiveCharacterTextSplitter

from ...core.config import get_settings
from ...domain.entities import Chunk, Document
from ...domain.services import ITextSplitterService

settings = get_settings()


class LangChainTextSplitter(ITextSplitterService):
    """LangChain implementation of text splitter."""

    def __init__(self) -> None:
        """Initialize text splitter."""
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.chunk_size,
            chunk_overlap=settings.chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", " ", ""],
        )

    def split_document(self, document: Document) -> List[Chunk]:
        """Split a document into chunks."""
        texts = self.splitter.split_text(document.content)
        
        chunks = []
        for idx, text in enumerate(texts):
            chunk = Chunk(
                document_id=document.id,
                content=text,
                chunk_index=idx,
                metadata={
                    **document.metadata,
                    "source": document.source,
                },
            )
            chunks.append(chunk)
        
        return chunks

    def split_text(self, text: str, metadata: dict = None) -> List[str]:
        """Split text into chunks."""
        return self.splitter.split_text(text)
