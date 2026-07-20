from beanie import PydanticObjectId
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response

from app.core.deps import get_current_user
from app.models.analysis import Analysis
from app.models.interview_set import InterviewSet
from app.models.resume import Resume
from app.models.user import User
from app.services.report_generator import generate_analysis_report_pdf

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
            "atsScore": analysis_doc.ats_score,
            "atsNotes": analysis_doc.ats_notes,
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


@router.get("/{resume_id}/report")
async def download_report(resume_id: PydanticObjectId, current_user: User = Depends(get_current_user)):
    """
    Bonus feature (SOW): downloadable PDF report combining the resume's
    analysis and, if generated, its interview prep questions.
    """
    resume_doc = await Resume.get(resume_id)
    if not resume_doc or resume_doc.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Resume not found")

    analysis_doc = (
        await Analysis.find(Analysis.resume_id == resume_id, Analysis.user_id == current_user.id)
        .sort(-Analysis.created_at)
        .first_or_none()
    )
    if not analysis_doc:
        raise HTTPException(
            status_code=400,
            detail="Run analysis on this resume before downloading a report.",
        )

    interview_doc = (
        await InterviewSet.find(
            InterviewSet.resume_id == resume_id, InterviewSet.user_id == current_user.id
        )
        .sort(-InterviewSet.created_at)
        .first_or_none()
    )

    pdf_bytes = generate_analysis_report_pdf(resume_doc.original_file_name, analysis_doc, interview_doc)

    safe_name = resume_doc.original_file_name.rsplit(".", 1)[0]
    filename = f"{safe_name}_analysis_report.pdf"

    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
