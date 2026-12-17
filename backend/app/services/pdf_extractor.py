import pymupdf


class PDFExtractionError(Exception):
    pass


def extract_pdf_text(pdf_bytes: bytes) -> dict:
    """
    Extract selectable text from a PDF held in memory.
    Returns extracted text and basic document information.
    """

    try:
        document = pymupdf.open(stream=pdf_bytes, filetype="pdf")

        if document.is_encrypted:
            document.close()
            raise PDFExtractionError("Password-protected PDFs are not supported.")

        pages = []
        for page_number, page in enumerate(document, start=1):
            page_text = page.get_text("text").strip()

            if page_text:
                pages.append(
                    f"--- PAGE {page_number} ---\n{page_text}"
                )

        page_count = len(document)
        document.close()

        extracted_text = "\n\n".join(pages).strip()

        if not extracted_text:
            raise PDFExtractionError(
                "No selectable text found. This PDF may be scanned; OCR is required."
            )

        return {
            "text": extracted_text,
            "page_count": page_count,
            "character_count": len(extracted_text),
        }

    except PDFExtractionError:
        raise
    except Exception as exc:
        raise PDFExtractionError(
            "Unable to read this PDF. Please upload a valid VTU marks card."
        ) from exc
