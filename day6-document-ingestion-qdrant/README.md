# Document Ingestion Pipeline (FastAPI + Qdrant)

A modular, production-structured document ingestion backend built with **FastAPI**, **PyMuPDF**, **Sentence Transformers**, and **Qdrant Vector Database**.

## Pipeline Architecture
`PDF Upload` -> `File Validation` -> `Page-wise Text Extraction` -> `Overlapping Chunking + Metadata` -> `384-D Vector Embeddings` -> `Qdrant Batch Upsert`

## Project Structure
```text
day6-document-ingestion-qdrant/
├── app/
│   ├── api/routes.py             # REST API endpoints (/ingest, /collection-info)
│   ├── schemas/document.py       # Pydantic response models
│   ├── services/
│   │   ├── pdf_extractor.py      # PyMuPDF page-wise text extraction
│   │   ├── chunker.py            # Overlapping chunking & metadata attachment
│   │   ├── embedding.py          # SentenceTransformers (all-MiniLM-L6-v2)
│   │   └── qdrant_store.py       # Qdrant collection management & batch upsert
│   ├── utils/file_validation.py  # PDF format & size validation
│   ├── config.py                 # Environment configuration
│   ├── dependencies.py           # FastAPI dependency injection
│   └── main.py                   # App initialization & lifespan management
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md 