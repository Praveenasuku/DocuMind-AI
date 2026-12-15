
from pathlib import Path

from pypdf import PdfReader
from docx import Document as DocxDocument

from database import SessionLocal
from document_models import Document


def extract_text(file_path: Path, file_type: str) -> str:

    if file_type == ".txt":

        return file_path.read_text(encoding="utf-8")

    elif file_type == ".pdf":

        reader = PdfReader(str(file_path))

        text = ""

        for page in reader.pages:
            text += page.extract_text() or ""

        return text

    elif file_type == ".docx":

        doc = DocxDocument(str(file_path))

        text = ""

        for paragraph in doc.paragraphs:
            text += paragraph.text + "\n"

        return text

    else:
        raise ValueError("Unsupported file type")


def process_document(document_id: int):

    db = SessionLocal()

    try:

        document = db.query(Document).filter(
            Document.id == document_id
        ).first()

        if document is None:
            return

        # Update status to processing
        document.processing_status = "processing"
        db.commit()

        file_path = Path(document.file_path)

        # Extract text from the uploaded file
        extracted_text = extract_text(
            file_path,
            document.file_type
        )

        # Save extracted text
        document.extracted_text = extracted_text
        document.processing_status = "completed"
        document.processing_error = None

        db.commit()

        print(f"Document {document_id} processed successfully")

    except Exception as error:

        db.rollback()

        document = db.query(Document).filter(
            Document.id == document_id
        ).first()

        if document:

            document.processing_status = "failed"
            document.processing_error = str(error)

            db.commit()

        print("Document processing failed:", error)

    finally:
        db.close()
