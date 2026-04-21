from azure.search.documents.indexes import SearchIndexClient
from azure.search.documents import SearchClient
from azure.search.documents.indexes.models import (
    SearchIndex,
    SearchField,
    SearchFieldDataType,
    VectorSearch,
    VectorSearchProfile,
    HnswAlgorithmConfiguration,
)
from azure.core.credentials import AzureKeyCredential
from typing import List
from app.core.config import settings


class AzureSearchService:
    def __init__(self):
        self.endpoint = settings.azure_search_endpoint
        self.credential = AzureKeyCredential(settings.azure_search_api_key)
        self.index_name = settings.azure_search_index_name

        self.index_client = SearchIndexClient(
            endpoint=self.endpoint, credential=self.credential
        )

        self.search_client = SearchClient(
            endpoint=self.endpoint,
            index_name=self.index_name,
            credential=self.credential,
        )

    # ✅ STEP 7A — Create Index (idempotent)
    def create_index_if_not_exists(self, embedding_dim: int):
        try:
            self.index_client.get_index(self.index_name)
            return
        except Exception:
            pass

        fields = [
            SearchField(name="id", type=SearchFieldDataType.String, key=True),
            SearchField(name="content", type=SearchFieldDataType.String),
            SearchField(name="source", type=SearchFieldDataType.String),
            SearchField(name="page_number", type=SearchFieldDataType.Int32),
            SearchField(
                name="embedding",
                type=SearchFieldDataType.Collection(SearchFieldDataType.Single),
                vector_search_dimensions=embedding_dim,
                vector_search_profile_name="ragProfile",
            ),
        ]

        vector_search = VectorSearch(
            profiles=[
                VectorSearchProfile(
                    name="ragProfile", algorithm_configuration_name="hnswConfig"
                )
            ],
            algorithms=[HnswAlgorithmConfiguration(name="hnswConfig")],
        )

        index = SearchIndex(
            name=self.index_name, fields=fields, vector_search=vector_search
        )

        self.index_client.create_index(index)

    # ✅ STEP 7B — Upload documents
    def upload_documents(self, documents: List[dict]):
        """
        documents: list of dicts with keys:
        id, content, source, page_number, embedding
        """
        self.search_client.upload_documents(documents)
