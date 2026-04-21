from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    azure_storage_connection_string: str
    azure_blob_container_name: str

    azure_openai_endpoint: str
    azure_openai_api_key: str
    azure_openai_api_version: str
    azure_openai_embedding_deployment: str
    azure_openai_chat_deployment: str

    azure_search_endpoint: str
    azure_search_api_key: str
    azure_search_index_name: str

    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
