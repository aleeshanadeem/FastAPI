from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.api.routes import router
from app.services.embedding import EmbeddingService
from app.services.qdrant_store import QdrantStore


@asynccontextmanager
async def lifespan(app: FastAPI):

    # Initialize embedding model once
    app.state.embedding_service = EmbeddingService()

    # Initialize Qdrant connection and collection
    app.state.qdrant_store = QdrantStore()

    yield


app = FastAPI(
    title="Document Ingestion API",
    description=(
        "A professional document ingestion pipeline "
        "using FastAPI, Sentence Transformers and Qdrant."
    ),
    version="1.0.0",
    lifespan=lifespan
)


app.include_router(
    router,
    prefix="/api/v1"
)


@app.get("/")
def root():

    return {
        "message": "Document Ingestion API is running."
    }


@app.get("/health")
def health():

    return {
        "status": "healthy",
        "service": "Document Ingestion API"
    }
