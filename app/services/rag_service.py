from typing import List
from openai import AzureOpenAI

from app.core.config import settings
from app.services.embedding_service import EmbeddingService
from app.services.azure_search_service import AzureSearchService
from app.core.errors import RetrievalError, GenerationError


class RagService:
    def __init__(self):
        self.embedding_service = EmbeddingService()
        self.search_service = AzureSearchService()

        self.chat_client = AzureOpenAI(
            api_key=settings.azure_openai_api_key,
            api_version=settings.azure_openai_api_version,
            azure_endpoint=settings.azure_openai_endpoint,
        )

        self.chat_deployment = settings.azure_openai_chat_deployment

    # ✅ STEP 9A — Retrieve relevant chunks
    def retrieve_context(self, query: str, top_k: int = 5) -> List[str]:
        try:
            query_embedding = self.embedding_service.embed_query(query)

            results = self.search_service.search_client.search(
                search_text=None,
                vector_queries=[
                    {
                        "vector": query_embedding,
                        "k": top_k,
                        "fields": "embedding",
                    }
                ],
                select=["content", "source", "page_number"],
            )

            contexts = []
            for result in results:
                contexts.append(
                    f"Source: {result['source']} (page {result['page_number']})\n"
                    f"{result['content']}"
                )

            return contexts
        except Exception as e:
            raise RetrievalError("LLM completion failed") from e

    # ✅ STEP 9B — Generate grounded answer
    def generate_answer(self, question: str) -> str:
        try:

            contexts = self.retrieve_context(question)

            context_text = "\n\n---\n\n".join(contexts)

            system_prompt = (
                "You are a helpful assistant. "
                "Answer the question strictly using the provided context. "
                "If the answer is not present, say you don't know."
            )

            user_prompt = f"""
    Context:
    {context_text}

    Question:
    {question}

    Answer:
    """

            response = self.chat_client.chat.completions.create(
                model=self.chat_deployment,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=0.2,
            )

            return response.choices[0].message.content

        except Exception as e:
            raise GenerationError("LLM completion failed") from e
