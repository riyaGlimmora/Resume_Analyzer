from datetime import datetime, timezone
from enum import Enum

from beanie import Document, Indexed, PydanticObjectId
from pydantic import BaseModel, Field


class Difficulty(str, Enum):
    easy = "Easy"
    medium = "Medium"
    hard = "Hard"


class InterviewQuestion(BaseModel):
    # protected_namespaces cleared because "model_answer_or_hint" starts with
    # pydantic's reserved "model_" prefix, which otherwise triggers a warning
    model_config = {"protected_namespaces": ()}

    question: str
    difficulty: Difficulty
    category: str = "General"
    model_answer_or_hint: str = ""


class InterviewSet(Document):
    user_id: Indexed(PydanticObjectId)
    resume_id: Indexed(PydanticObjectId)
    target_role: str
    questions: list[InterviewQuestion] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    class Settings:
        name = "interview_sets"
