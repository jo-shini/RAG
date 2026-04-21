import uuid
from typing import List

from app.services.blob_service import BlobService
from app.services.pdf_service import PdfService
from app.utils.text_chunker import TextChunker
from app.services.embedding_service import EmbeddingService
from app.services.azure_search_service import AzureSearchService
from app.models.schemas import DocumentChunk


class IngestionService:
    def __init__(self):
        self.blob_service = BlobService()
        self.pdf_service = PdfService()
        self.chunker = TextChunker()
        self.embedding_service = EmbeddingService()
        self.search_service = AzureSearchService()

    def run_ingestion(self):
        # 1️⃣ Download PDFs
        pdf_files = self.blob_service.download_pdfs()

        all_chunks: List[DocumentChunk] = []

        # 2️⃣ Extract text & tables from PDFs
        for pdf_path in pdf_files:
            documents = self.pdf_service.extract_documents(pdf_path)
            all_chunks.extend(documents)

        # 3️⃣ Chunk documents
        chunked_docs = self.chunker.chunk_documents(all_chunks)
        print("chunked docs")

        # 4️⃣ Generate embeddings
        texts = [doc.content for doc in chunked_docs]
        # print(texts[0])
        embeddings = self.embedding_service.embed_texts(texts)
        print("embeddings", embeddings)

        embedding_dim = len(embeddings[0])

        # 5️⃣ Ensure Azure AI Search index exists
        self.search_service.create_index_if_not_exists(embedding_dim=embedding_dim)

        # 6️⃣ Prepare documents for Azure AI Search
        search_documents = []
        for doc, emb in zip(chunked_docs, embeddings):
            search_documents.append(
                {
                    "id": str(uuid.uuid4()),
                    "content": doc.content,
                    "source": doc.source,
                    "page_number": doc.page_number or 0,
                    "embedding": emb,
                }
            )

        # 7️⃣ Upload to Azure AI Search
        self.search_service.upload_documents(search_documents)
