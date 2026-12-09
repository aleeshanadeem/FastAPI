from app.config import CHUNK_SIZE, CHUNK_OVERLAP


def split_into_chunks(text: str) -> list[str]:
    if not text.strip():
        return []

    chunks = []
    start = 0
    text_length = len(text)

    while start < text_length:
        end = min(start + CHUNK_SIZE, text_length)
        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end == text_length:
            break

        start = end - CHUNK_OVERLAP

    return chunks


def create_document_chunks(
    extracted_pages: list[dict],
    document_id: str,
    filename: str
) -> list[dict]:
    all_chunks = []
    chunk_index = 0

    for page in extracted_pages:
        page_text = page.get("text", "")
        page_number = page.get("page_number", 1)
        page_chunks = split_into_chunks(page_text)

        for chunk_text in page_chunks:
            all_chunks.append({
                "text": chunk_text,
                "document_id": document_id,
                "filename": filename,
                "page_number": page_number,
                "chunk_index": chunk_index,
                "file_type": "pdf"
            })
            chunk_index += 1

    return all_chunks