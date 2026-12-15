
from sqlalchemy import (
    Column,
    Integer,
    String,
    ForeignKey,
    DateTime,
    Text
)

from sqlalchemy.sql import func

from database import Base


class Document(Base):

    __tablename__ = "documents"

    # Primary key
    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    # User who uploaded the document
    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False
    )

    # Original uploaded filename
    original_name = Column(
        String(255),
        nullable=False
    )

    # Unique filename stored in uploads folder
    stored_name = Column(
        String(255),
        unique=True,
        nullable=False
    )

    # Physical file location
    file_path = Column(
        String(500),
        nullable=False
    )

    # File extension
    file_type = Column(
        String(50),
        nullable=False
    )

    # File size in bytes
    file_size = Column(
        Integer,
        nullable=False
    )

    # Background processing status
    processing_status = Column(
        String(30),
        default="pending",
        nullable=False
    )

    # Extracted text from PDF, DOCX or TXT
    extracted_text = Column(
        Text,
        nullable=True
    )

    # Error message if processing fails
    processing_error = Column(
        Text,
        nullable=True
    )

    # Upload date and time
    uploaded_at = Column(
        DateTime,
        server_default=func.now()
    )
