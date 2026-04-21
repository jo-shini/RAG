import os
from azure.storage.blob import BlobServiceClient
from app.core.config import settings

class BlobService:
    def __init__(self):
        self.blob_service_client = BlobServiceClient.from_connection_string(
            settings.azure_storage_connection_string
        )
        self.container_name = settings.azure_blob_container_name
        self.download_dir = "data/pdfs"
        
        os.makedirs(self.download_dir, exist_ok=True)
        
    def download_pdfs(self)->list[str]:
        """
        Downloads all PDF files from Azure Blob container
        and returns list of local file paths.
        """
        container_client = self.blob_service_client.get_container_client(self.container_name)
        local_files = []
        
        for blob in container_client.list_blobs():
            if not blob.name.lower().endswith(".pdf"):
                continue
            local_path = os.path.join(self.download_dir,blob.name)
            
            with open(local_path,"wb")as file:
                blob_client = container_client.get_blob_client(blob.name)
                file.write(blob_client.download_blob().readall())
            
            local_files.append(local_path)
        return local_files
        