
import pymupdf


def extract_text_from_pdf(pdf_bytes: bytes) -> list[dict]:
    """
    Extract text from each PDF page.
    Returns page-wise extracted text.
    """

    extracted_pages = []

    try:
        with pymupdf.open(
            stream=pdf_bytes,
            filetype="pdf"
        ) as document:

            if document.is_encrypted:
                raise ValueError(
                    "Password-protected PDFs are not supported."
                )

            for page_number, page in enumerate(document, start=1):

                text = page.get_text("text", sort=True)

                text = text.strip()

                if text:
                    extracted_pages.append({
                        "page_number": page_number,
                        "text": text
                    })

    except Exception as error:
        if isinstance(error, ValueError):
            raise

        raise ValueError(
            "Unable to extract text from this PDF."
        ) from error

    if not extracted_pages:
        raise ValueError(
            "No readable text found in PDF. "
            "Scanned PDFs require OCR."
        )

    return extracted_pages
