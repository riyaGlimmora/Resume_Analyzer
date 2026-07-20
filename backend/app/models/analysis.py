from datetime import datetime, timezone

from beanie import Document, Indexed, PydanticObjectId
from pydantic import Field


class Analysis(Document):
    user_id: Indexed(PydanticObjectId)
    resume_id: Indexed(PydanticObjectId)
    extracted_skills: list[str] = Field(default_factory=list)
    experience_summary: str = ""
    strengths: list[str] = Field(default_factory=list)
    missing_skills: list[str] = Field(default_factory=list)
    suggested_improvements: list[str] = Field(default_factory=list)
    resume_score: int = Field(ge=0, le=100)
    ats_score: int = Field(default=0, ge=0, le=100)
    ats_notes: list[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    class Settings:
        name = "analyses"
