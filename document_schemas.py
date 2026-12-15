
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class DocumentResponse(BaseModel):

    id: int

    user_id: int

    original_name: str

    file_type: str

    file_size: int

    processing_status: str

    uploaded_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )


class DocumentDetailResponse(DocumentResponse):

    extracted_text: str | None = None

    processing_error: str | None = None
