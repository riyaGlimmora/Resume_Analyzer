from pypdf import PdfReader


def extract_text_from_pdf(file_path: str) -> str:
    """
    Extracts raw text from a PDF file on disk.
    Kept as its own function so both the upload flow and any future
    re-parse endpoint can call the same logic.
    """
    reader = PdfReader(file_path)
    text_parts = [page.extract_text() or "" for page in reader.pages]
    return "\n".join(text_parts).strip()
