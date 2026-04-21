# Ingestion Flow
# API → Blob Service → PDF Service → Chunker
#     → Embedding Service → Vector Store

from fastapi import APIRouter, HTTPException
from app.services.ingestion_service import IngestionService
from app.core.errors import IngestionError

router = APIRouter(prefix="/ingest", tags=["Ingestion"])


@router.post("/")
def ingest_documents():
    try:
        ingestion_service = IngestionService()
        ingestion_service.run_ingestion()

        return {"status": "success", "message": "Documents ingested successfully"}

    except IngestionError as e:
        # Known ingestion failure (Blob, PDF, embedding, search)
        raise HTTPException(status_code=502, detail=f"Ingestion failed: {str(e)}")

    except Exception:
        # Unknown / programming errors
        raise HTTPException(
            status_code=500, detail="Unexpected server error during ingestion"
        )
