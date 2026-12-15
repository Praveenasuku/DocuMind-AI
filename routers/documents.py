
from pathlib import Path
from uuid import uuid4
import zipfile

from fastapi import (
    APIRouter,
    BackgroundTasks,
    Depends,
    File,
    HTTPException,
    UploadFile,
    status
)

from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from database import get_db
from document_models import Document
from document_schemas import DocumentResponse
from routers.auth import get_current_user
from services.document_processor import process_document


router = APIRouter(
    prefix="/documents",
    tags=["Documents"]
)

# Folder to store uploaded files
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

# Maximum file size: 10 MB
MAX_FILE_SIZE = 10 * 1024 * 1024

# Allowed file extensions
ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt"}


# 1. UPLOAD DOCUMENT
@router.post(
    "/upload",
    response_model=DocumentResponse,
    status_code=status.HTTP_201_CREATED
)
def upload_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    original_name = Path(
        file.filename or "uploaded_file"
    ).name

    extension = Path(original_name).suffix.lower()

    # Validate extension
    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Only PDF, DOCX and TXT files are allowed"
        )

    # Generate unique filename
    stored_name = f"{uuid4().hex}{extension}"

    destination = UPLOAD_DIR / stored_name

    file_size = 0
    first_chunk = b""

    try:

        # Save uploaded file
        with destination.open("wb") as output_file:

            while True:

                chunk = file.file.read(1024 * 1024)

                if not chunk:
                    break

                if not first_chunk:
                    first_chunk = chunk[:16]

                file_size += len(chunk)

                if file_size > MAX_FILE_SIZE:
                    raise HTTPException(
                        status_code=400,
                        detail="File size must not exceed 10 MB"
                    )

                output_file.write(chunk)

        # Validate PDF
        if extension == ".pdf":

            if not first_chunk.startswith(b"%PDF-"):
                raise HTTPException(
                    status_code=400,
                    detail="Invalid PDF file"
                )

        # Validate DOCX
        if extension == ".docx":

            if not zipfile.is_zipfile(destination):
                raise HTTPException(
                    status_code=400,
                    detail="Invalid DOCX file"
                )

        # Validate TXT
        if extension == ".txt":

            try:
                destination.read_text(encoding="utf-8")

            except UnicodeDecodeError:
                raise HTTPException(
                    status_code=400,
                    detail="TXT file must use UTF-8 encoding"
                )

        # Save document details in MySQL
        document = Document(
            user_id=current_user.id,
            original_name=original_name,
            stored_name=stored_name,
            file_path=str(destination),
            file_type=extension,
            file_size=file_size,
            processing_status="pending"
        )

        db.add(document)
        db.commit()
        db.refresh(document)

        # Add background processing task
        background_tasks.add_task(
            process_document,
            document.id
        )

        return document

    except Exception:

        if destination.exists():
            destination.unlink()

        db.rollback()
        raise

    finally:
        file.file.close()


# 2. GET MY DOCUMENTS
@router.get(
    "/",
    response_model=list[DocumentResponse]
)
def get_my_documents(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    documents = db.query(Document).filter(
        Document.user_id == current_user.id
    ).all()

    return documents


# 3. DOWNLOAD DOCUMENT
@router.get("/{document_id}/download")
def download_document(
    document_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    document = db.query(Document).filter(
        Document.id == document_id,
        Document.user_id == current_user.id
    ).first()

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    file_path = UPLOAD_DIR / document.stored_name

    if not file_path.is_file():
        raise HTTPException(
            status_code=404,
            detail="File not found in storage"
        )

    return FileResponse(
        path=file_path,
        filename=document.original_name,
        media_type="application/octet-stream"
    )


# 4. DELETE DOCUMENT
@router.delete("/{document_id}")
def delete_document(
    document_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    document = db.query(Document).filter(
        Document.id == document_id,
        Document.user_id == current_user.id
    ).first()

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    file_path = UPLOAD_DIR / document.stored_name

    db.delete(document)
    db.commit()

    if file_path.exists():
        file_path.unlink()

    return {
        "message": "Document deleted successfully"
    }
