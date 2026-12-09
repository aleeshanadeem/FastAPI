from uuid import uuid4
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from app.config import QDRANT_URL, QDRANT_PATH, COLLECTION_NAME, VECTOR_SIZE


class QdrantStore:
    def __init__(self):
        if QDRANT_URL:
            self.client = QdrantClient(url=QDRANT_URL)
        else:
            self.client = QdrantClient(path=QDRANT_PATH)

        self.collection_name = COLLECTION_NAME
        self.create_collection()

    def create_collection(self):
        if not self.client.collection_exists(collection_name=self.collection_name):
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=VectorParams(
                    size=VECTOR_SIZE,
                    distance=Distance.COSINE
                )
            )

    def upsert_chunks(self, chunks: list[dict], embeddings: list[list[float]]) -> int:
        points = [
            PointStruct(
                id=str(uuid4()),
                vector=embedding,
                payload=chunk
            )
            for chunk, embedding in zip(chunks, embeddings)
        ]

        batch_size = 64
        for i in range(0, len(points), batch_size):
            batch = points[i:i + batch_size]
            self.client.upsert(
                collection_name=self.collection_name,
                points=batch
            )

        return len(points)

    def get_collection_info(self) -> dict:
        info = self.client.get_collection(collection_name=self.collection_name)
        return {
            "collection_name": self.collection_name,
            "points_count": info.points_count,
            "status": str(info.status)
        }