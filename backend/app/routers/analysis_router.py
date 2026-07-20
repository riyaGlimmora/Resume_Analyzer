from beanie import PydanticObjectId
from fastapi import APIRouter, Depends, HTTPException

from app.core.deps import get_current_user
from app.models.analysis import Analysis
from app.models.resume import Resume, ResumeStatus
from app.models.user import User
from app.services.llm_service import analyze_resume

router = APIRouter(prefix="/api/analysis", tags=["analysis"])


@router.post("/{resume_id}", status_code=201)
async def create_analysis(resume_id: PydanticObjectId, current_user: User = Depends(get_current_user)):
    resume_doc = await Resume.get(resume_id)
    if not resume_doc or resume_doc.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Resume not found")

    if not resume_doc.extracted_text.strip():
        raise HTTPException(
            status_code=400,
            detail="This resume has no extracted text yet, so it cannot be analyzed. Try re-uploading.",
        )

    # Call the LLM abstraction — swapping providers only ever touches llm_service.py
    result = analyze_resume(resume_doc.extracted_text)

    analysis_doc = Analysis(
        user_id=current_user.id,
        resume_id=resume_doc.id,
        extracted_skills=result.get("extractedSkills", []),
        experience_summary=result.get("experienceSummary", ""),
        strengths=result.get("strengths", []),
        missing_skills=result.get("missingSkills", []),
        suggested_improvements=result.get("suggestedImprovements", []),
        resume_score=result.get("resumeScore", 0),
        ats_score=result.get("atsScore", 0),
        ats_notes=result.get("atsNotes", []),
    )
    await analysis_doc.insert()

    resume_doc.status = ResumeStatus.analyzed
    await resume_doc.save()

    return {"message": "Analysis complete", "analysis": analysis_doc}


@router.get("/{resume_id}")
async def get_analysis(resume_id: PydanticObjectId, current_user: User = Depends(get_current_user)):
    analysis_doc = (
        await Analysis.find(Analysis.resume_id == resume_id, Analysis.user_id == current_user.id)
        .sort(-Analysis.created_at)
        .first_or_none()
    )
    if not analysis_doc:
        raise HTTPException(status_code=404, detail="No analysis found for this resume yet")
    return {"analysis": analysis_doc}
