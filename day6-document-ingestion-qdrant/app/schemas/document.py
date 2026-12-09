
from pydantic import BaseModel


class IngestionResponse(BaseModel):
    success: bool
    message: str
    document_id: str
    filename: str
    total_pages: int
    total_chunks: int
    collection_name: str


class CollectionInfoResponse(BaseModel):
    collection_name: str
    points_count: int | None
    status: str
