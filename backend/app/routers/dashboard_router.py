from beanie import PydanticObjectId
from fastapi import APIRouter, Depends, HTTPException

from app.core.deps import get_current_user
from app.models.analysis import Analysis
from app.models.interview_set import InterviewSet
from app.models.resume import Resume
from app.models.user import User

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


@router.get("/{resume_id}")
async def get_dashboard(resume_id: PydanticObjectId, current_user: User = Depends(get_current_user)):
    """
    Aggregates everything the SOW's Dashboard module needs into one call:
    resume score, skills identified, missing skills, suggested learning
    areas, and generated interview questions — so the frontend doesn't
    have to make three separate round trips and stitch them together itself.
    """
    resume_doc = await Resume.get(resume_id)
    if not resume_doc or resume_doc.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Resume not found")

    analysis_doc = (
        await Analysis.find(Analysis.resume_id == resume_id, Analysis.user_id == current_user.id)
        .sort(-Analysis.created_at)
        .first_or_none()
    )

    interview_doc = (
        await InterviewSet.find(
            InterviewSet.resume_id == resume_id, InterviewSet.user_id == current_user.id
        )
        .sort(-InterviewSet.created_at)
        .first_or_none()
    )

    return {
        "resume": {
            "id": str(resume_doc.id),
            "originalFileName": resume_doc.original_file_name,
            "status": resume_doc.status,
            "createdAt": resume_doc.created_at,
        },
        "analysis": {
            "resumeScore": analysis_doc.resume_score,
            "extractedSkills": analysis_doc.extracted_skills,
            "missingSkills": analysis_doc.missing_skills,
            "suggestedImprovements": analysis_doc.suggested_improvements,
            "experienceSummary": analysis_doc.experience_summary,
            "strengths": analysis_doc.strengths,
        }
        if analysis_doc
        else None,
        "interview": {
            "targetRole": interview_doc.target_role,
            "questions": interview_doc.questions,
        }
        if interview_doc
        else None,
        # Lets the frontend show helpful prompts like "run analysis first"
        # instead of just an empty dashboard with no explanation
        "meta": {
            "hasAnalysis": analysis_doc is not None,
            "hasInterviewSet": interview_doc is not None,
        },
    }
