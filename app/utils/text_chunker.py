from typing import List
from app.models.schemas import DocumentChunk


class TextChunker:
    def __init__(self, chunk_size: int = 500, overlap: int = 80):
        self.chunk_size = chunk_size
        self.overlap = overlap

    def chunk_documents(self, documents: List[DocumentChunk]) -> List[DocumentChunk]:
        chunked_docs: List[DocumentChunk] = []

        for doc in documents:
            text = doc.content
            start = 0

            while start < len(text):
                end = start + self.chunk_size
                chunk_text = text[start:end]

                chunked_docs.append(
                    DocumentChunk(
                        content=chunk_text,
                        source=doc.source,
                        page_number=doc.page_number,
                        content_type=doc.content_type,
                    )
                )

                start = end - self.overlap

        return chunked_docs
