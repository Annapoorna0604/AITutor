from pathlib import Path

from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from database import get_db
from models.student import Student
from models.session import TutorSession
from schemas.tutor import UploadResponse
from utils.dependencies import get_current_student
from utils.image import save_upload
from config import get_settings

settings = get_settings()
router = APIRouter(prefix="/api", tags=["upload"])


@router.post("/upload", response_model=UploadResponse)
async def upload_image(
    session_id: int = Form(...),
    file: UploadFile = File(...),
    current_student: Student = Depends(get_current_student),
    db: AsyncSession = Depends(get_db),
):
    # Enforce IDOR Write Prevention: Verify session belongs to the current student
    result = await db.execute(
        select(TutorSession).where(
            TutorSession.id == session_id,
            TutorSession.student_id == current_student.id,
        )
    )
    if not result.scalar_one_or_none():
        raise HTTPException(404, "Session not found")

    file_path, _b64, _mime = await save_upload(file, session_id)
    filename = Path(file_path).name
    image_id = Path(filename).stem

    return UploadResponse(
        image_id=image_id,
        file_path=file_path,
        preview_url=f"/api/uploads/{session_id}/{filename}",
    )


@router.get("/uploads/{session_id}/{filename}")
async def serve_upload(
    session_id: int,
    filename: str,
    current_student: Student = Depends(get_current_student),
    db: AsyncSession = Depends(get_db),
):
    """Serve uploaded images back to the frontend for preview."""
    # Enforce IDOR Read Prevention: Verify session belongs to the current student
    result = await db.execute(
        select(TutorSession).where(
            TutorSession.id == session_id,
            TutorSession.student_id == current_student.id,
        )
    )
    if not result.scalar_one_or_none():
        raise HTTPException(404, "Session not found")

    # Enforce Path Traversal Prevention: Ensure filename does not attempt directory navigation
    if not filename or "/" in filename or "\\" in filename or ".." in filename:
        raise HTTPException(400, "Invalid filename")

    file_path = Path(settings.upload_dir) / str(session_id) / filename
    
    # Absolute confirmation of path containment
    try:
        resolved_path = file_path.resolve()
        expected_dir = (Path(settings.upload_dir) / str(session_id)).resolve()
        if not resolved_path.is_relative_to(expected_dir):
            raise HTTPException(403, "Access denied")
    except Exception:
        raise HTTPException(400, "Invalid path")

    if not file_path.exists():
        raise HTTPException(404, "Image not found")
        
    return FileResponse(str(file_path), media_type="image/jpeg")
