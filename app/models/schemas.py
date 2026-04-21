from typing import List, Optional
from pydantic import BaseModel


class DocumentChunk(BaseModel):
    content: str
    source: str
    page_number: Optional[int] = None
    content_type: str
