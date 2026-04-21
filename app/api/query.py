# Query Flow
# API → Embedding Service → Vector Store
#     → RAG Service → Azure OpenAI Chat

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.services.rag_service import RagService
from app.core.errors import RetrievalError, GenerationError

router = APIRouter(prefix="/query", tags=["Query"])


class QueryRequest(BaseModel):
    question: str


@router.post("/")
def query_documents(request: QueryRequest):
    if not request.question.strip():
        raise HTTPException(status_code=400, detail="Question must not be empty")

    try:
        rag_service = RagService()
        answer = rag_service.generate_answer(request.question)

        return {"question": request.question, "answer": answer}

    except RetrievalError as e:
        raise HTTPException(status_code=502, detail=f"Retrieval failed: {str(e)}")

    except GenerationError as e:
        raise HTTPException(status_code=502, detail=f"LLM generation failed: {str(e)}")

    except Exception:
        raise HTTPException(
            status_code=500, detail="Unexpected server error during query"
        )
