from uuid import uuid4
from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from app.dependencies import get_embedding_service, get_qdrant_store
from app.services.pdf_extractor import extract_text_from_pdf
from app.services.chunker import create_document_chunks
from app.schemas.document import IngestionResponse, CollectionInfoResponse
from app.utils.file_validation import validate_pdf
from app.config import COLLECTION_NAME

router = APIRouter(prefix="/documents", tags=["Document Ingestion"])


@router.post("/ingest", response_model=IngestionResponse)
async def ingest_document(
    file: UploadFile = File(...),
    embedding_service=Depends(get_embedding_service),
    qdrant_store=Depends(get_qdrant_store)
):
    pdf_bytes = await validate_pdf(file)
    document_id = str(uuid4())

    try:
        extracted_pages = extract_text_from_pdf(pdf_bytes)
        chunks = create_document_chunks(
            extracted_pages=extracted_pages,
            document_id=document_id,
            filename=file.filename
        )

        if not chunks:
            raise HTTPException(
                status_code=400,
                detail="No readable text found in the PDF (scanned PDFs are not supported)."
            )

        texts = [chunk["text"] for chunk in chunks]
        embeddings = embedding_service.generate_embeddings(texts)
        total_stored = qdrant_store.upsert_chunks(chunks=chunks, embeddings=embeddings)

        return IngestionResponse(
            success=True,
            message="Document processed and stored successfully.",
            document_id=document_id,
            filename=file.filename,
            total_pages=len(extracted_pages),
            total_chunks=total_stored,
            collection_name=COLLECTION_NAME
        )
    except HTTPException as he:
        raise he
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")


@router.get("/collection-info", response_model=CollectionInfoResponse)
def collection_info(qdrant_store=Depends(get_qdrant_store)):
    info = qdrant_store.get_collection_info()
    return CollectionInfoResponse(**info)