import pdfplumber
import camelot

from typing import List
from app.models.schemas import DocumentChunk


class PdfService:
    def extract_documents(self, file_path: str) -> list[DocumentChunk]:
        documents: list[DocumentChunk] = []

        # ---- Text extraction ----
        with pdfplumber.open(file_path) as pdf:
            for i, page in enumerate(pdf.pages):
                text = page.extract_text()
                if text:
                    documents.append(
                        DocumentChunk(
                            content=text.strip(),
                            source=file_path,
                            page_number=i + 1,
                            content_type="text",
                        )
                    )

        # ---- Table extraction ----
        try:
            tables = camelot.read_pdf(file_path, pages="all")
            for index, table in enumerate(tables):
                table_text = table.df.to_csv(index=False)
                documents.append(
                    DocumentChunk(
                        content=table_text.strip(),
                        source=file_path,
                        page_number=None,
                        content_type="table",
                    )
                )
        except Exception:
            # Table extraction failure should NOT break pipeline
            pass
        return documents
