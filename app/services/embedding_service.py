from openai import AzureOpenAI
from typing import List
from app.core.config import settings
from app.core.errors import IngestionError
import time


class EmbeddingService:
    def __init__(self):
        self.client = AzureOpenAI(
            api_key=settings.azure_openai_api_key,
            api_version=settings.azure_openai_api_version,
            azure_endpoint=settings.azure_openai_endpoint,
        )
        self.embedding_deployment = settings.azure_openai_embedding_deployment

    def embed_texts(self, texts: list[str], batch_size: int = 8):
        all_embeddings = []

        for i in range(0, len(texts), batch_size):
            batch = texts[i : i + batch_size]

            attempt = 0
            while attempt < 3:
                try:
                    print(f"Embedding batch {i//batch_size + 1}")

                    response = self.client.embeddings.create(
                        model=self.embedding_deployment, input=batch, timeout=60
                    )

                    batch_embeddings = [item.embedding for item in response.data]
                    all_embeddings.extend(batch_embeddings)
                    break  # ✅ success

                except Exception as e:
                    attempt += 1
                    wait_time = 2**attempt

                    print(f"Embedding failed, retrying in {wait_time}s: {e}")
                    time.sleep(wait_time)

                    if attempt == 3:
                        raise IngestionError(
                            "Azure OpenAI embedding failed after retries"
                        ) from e

        return all_embeddings

    def embed_query(self, query: str) -> List[float]:
        """
        Embeds a single query string
        """
        response = self.client.embeddings.create(
            model=self.embedding_deployment, input=[query]
        )
        return response.data[0].embedding
