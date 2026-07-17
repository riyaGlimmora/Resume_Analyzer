import os
import uuid
from pathlib import Path

from beanie import PydanticObjectId
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status

from app.core.deps import get_current_user
from app.models.resume import Resume, ResumeStatus
from app.models.user import User
from app.services.pdf_parser import extract_text_from_pdf

router = APIRouter(prefix="/api/resume", tags=["resume"])

UPLOAD_DIR = Path(__file__).resolve().parent.parent.parent / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB, matches the Node version's cap


@router.post("/upload", status_code=status.HTTP_201_CREATED)
async def upload_resume(
    resume: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
):
    is_pdf = resume.content_type == "application/pdf" or resume.filename.lower().endswith(".pdf")
    if not is_pdf:
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")

    contents = await resume.read()
    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="File exceeds the 5MB size limit")

    # Randomized filename on disk — never trust the client-supplied filename for storage,
    # avoids path traversal and collisions between users uploading "resume.pdf"
    stored_file_name = f"{uuid.uuid4().hex}.pdf"
    file_path = UPLOAD_DIR / stored_file_name

    with open(file_path, "wb") as f:
        f.write(contents)

    resume_doc = Resume(
        user_id=current_user.id,
        original_file_name=resume.filename,
        stored_file_name=stored_file_name,
        file_path=str(file_path),
        file_size=len(contents),
        mime_type=resume.content_type or "application/pdf",
        status=ResumeStatus.uploaded,
    )
    await resume_doc.insert()

    # Attempt text extraction right away; upload still succeeds even if this fails
    try:
        text = extract_text_from_pdf(str(file_path))
        resume_doc.extracted_text = text
        resume_doc.status = ResumeStatus.parsed
    except Exception:
        resume_doc.status = ResumeStatus.failed
    await resume_doc.save()

    return {
        "message": "Resume uploaded successfully",
        "resume": {
            "id": str(resume_doc.id),
            "originalFileName": resume_doc.original_file_name,
            "fileSize": resume_doc.file_size,
            "status": resume_doc.status,
            "createdAt": resume_doc.created_at,
        },
    }


@router.get("/")
async def list_resumes(current_user: User = Depends(get_current_user)):
    resumes = await Resume.find(Resume.user_id == current_user.id).sort(-Resume.created_at).to_list()
    return {
        "resumes": [
            {
                "id": str(r.id),
                "originalFileName": r.original_file_name,
                "fileSize": r.file_size,
                "status": r.status,
                "createdAt": r.created_at,
            }
            for r in resumes
        ]
    }


@router.get("/{resume_id}")
async def get_resume(resume_id: PydanticObjectId, current_user: User = Depends(get_current_user)):
    resume_doc = await Resume.get(resume_id)
    if not resume_doc or resume_doc.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Resume not found")
    return {"resume": resume_doc}


@router.delete("/{resume_id}")
async def delete_resume(resume_id: PydanticObjectId, current_user: User = Depends(get_current_user)):
    resume_doc = await Resume.get(resume_id)
    if not resume_doc or resume_doc.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Resume not found")

    if os.path.exists(resume_doc.file_path):
        os.remove(resume_doc.file_path)

    await resume_doc.delete()
    return {"message": "Resume deleted successfully"}
