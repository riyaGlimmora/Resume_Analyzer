from beanie import PydanticObjectId
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from app.core.deps import get_current_user
from app.models.interview_set import InterviewSet
from app.models.resume import Resume
from app.models.user import User
from app.services.llm_service import generate_interview_questions

router = APIRouter(prefix="/api/interview", tags=["interview"])


class InterviewRequest(BaseModel):
    target_role: str = Field(min_length=1, alias="targetRole")

    class Config:
        populate_by_name = True


@router.post("/{resume_id}", status_code=201)
async def create_interview_set(
    resume_id: PydanticObjectId,
    payload: InterviewRequest,
    current_user: User = Depends(get_current_user),
):
    resume_doc = await Resume.get(resume_id)
    if not resume_doc or resume_doc.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Resume not found")

    if not resume_doc.extracted_text.strip():
        raise HTTPException(
            status_code=400,
            detail="This resume has no extracted text yet, so questions cannot be generated.",
        )

    result = generate_interview_questions(resume_doc.extracted_text, payload.target_role)

    interview_doc = InterviewSet(
        user_id=current_user.id,
        resume_id=resume_doc.id,
        target_role=payload.target_role,
        questions=result.get("questions", []),
    )
    await interview_doc.insert()

    return {"message": "Interview questions generated", "interviewSet": interview_doc}


@router.get("/{resume_id}")
async def get_interview_set(resume_id: PydanticObjectId, current_user: User = Depends(get_current_user)):
    interview_doc = (
        await InterviewSet.find(
            InterviewSet.resume_id == resume_id, InterviewSet.user_id == current_user.id
        )
        .sort(-InterviewSet.created_at)
        .first_or_none()
    )
    if not interview_doc:
        raise HTTPException(status_code=404, detail="No interview set found for this resume yet")
    return {"interviewSet": interview_doc}
