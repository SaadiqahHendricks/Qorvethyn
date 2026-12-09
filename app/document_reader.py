
# ============================================
# QORVETHYN - DOCUMENT READER
# ============================================

from io import BytesIO
from pathlib import Path

from pypdf import PdfReader
from docx import Document


# Maximum extracted text sent to Gemini.
MAX_EXTRACTED_CHARACTERS = 20000


def extract_document(file):
    """
    Extracts text from PDF, DOCX and TXT files.

    Files are processed in memory and are not
    permanently saved to the computer.
    """

    filename = file.filename or "document"

    extension = Path(filename).suffix.lower()

    file_bytes = file.read()

    if not file_bytes:
        raise ValueError("The selected file is empty.")

    if extension == ".txt":

        text = file_bytes.decode(
            "utf-8-sig",
            errors="replace"
        )

    elif extension == ".pdf":

        reader = PdfReader(BytesIO(file_bytes))

        if reader.is_encrypted:
            raise ValueError(
                "Password-protected PDF files are not supported."
            )

        pages = []

        for page in reader.pages:
            pages.append(page.extract_text() or "")

        text = "\n".join(pages)

    elif extension == ".docx":

        document = Document(BytesIO(file_bytes))

        paragraphs = [
            paragraph.text
            for paragraph in document.paragraphs
        ]

        text = "\n".join(paragraphs)

        # Also extract text from tables.
        for table in document.tables:

            for row in table.rows:

                text += "\n" + " | ".join(
                    cell.text for cell in row.cells
                )

    else:

        raise ValueError(
            "Unsupported file type. Please upload PDF, DOCX or TXT."
        )

    text = text.strip()

    if not text:
        raise ValueError(
            "No readable text was found in this document."
        )

    # Limit document size before sending it to Gemini.
    if len(text) > MAX_EXTRACTED_CHARACTERS:

        text = (
            text[:MAX_EXTRACTED_CHARACTERS]
            + "\n\n[Document text was shortened because it exceeded the limit.]"
        )

    return {
        "filename": filename,
        "text": text
    }
