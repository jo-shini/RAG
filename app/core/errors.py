class RAGError(Exception):
    """Base class for all RAG-related errors."""


class IngestionError(RAGError):
    """Raised when ingestion pipeline fails."""


class RetrievalError(RAGError):
    """Raised when vector retrieval fails."""


class GenerationError(RAGError):
    """Raised when LLM generation fails."""
