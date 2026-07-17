from datetime import datetime, timezone
from enum import Enum

from beanie import Document, Indexed, PydanticObjectId
from pydantic import Field


class ResumeStatus(str, Enum):
    uploaded = "uploaded"
    parsed = "parsed"
    analyzed = "analyzed"
    failed = "failed"


class Resume(Document):
    user_id: Indexed(PydanticObjectId)
    original_file_name: str
    stored_file_name: str  # randomized name saved on disk, avoids collisions/traversal
    file_path: str
    file_size: int
    mime_type: str = "application/pdf"
    extracted_text: str = ""
    status: ResumeStatus = ResumeStatus.uploaded
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    class Settings:
        name = "resumes"
