from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from database import get_db
from models.student import Student
from models.session import TutorSession
from models.message import Message
from schemas.tutor import SessionCreate, SessionResponse, MessageResponse
from utils.dependencies import get_current_student

router = APIRouter(prefix="/api/session", tags=["session"])


@router.post("", response_model=SessionResponse, status_code=201)
async def create_session(
    body: SessionCreate,
    current_student: Student = Depends(get_current_student),
    db: AsyncSession = Depends(get_db),
):
    session = TutorSession(
        student_id=current_student.id,
        subject=body.subject,
        topic=body.topic,
        mode=body.mode,
    )
    db.add(session)
    await db.commit()
    await db.refresh(session)
    return session


@router.get("/{session_id}", response_model=SessionResponse)
async def get_session(
    session_id: int,
    current_student: Student = Depends(get_current_student),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(TutorSession).where(
            TutorSession.id == session_id,
            TutorSession.student_id == current_student.id,
        )
    )
    session = result.scalar_one_or_none()
    if not session:
        raise HTTPException(404, "Session not found")
    return session


@router.get("/{session_id}/messages", response_model=list[MessageResponse])
async def get_messages(
    session_id: int,
    current_student: Student = Depends(get_current_student),
    db: AsyncSession = Depends(get_db),
):
    # Verify ownership
    result = await db.execute(
        select(TutorSession).where(
            TutorSession.id == session_id,
            TutorSession.student_id == current_student.id,
        )
    )
    if not result.scalar_one_or_none():
        raise HTTPException(404, "Session not found")

    msgs = await db.execute(
        select(Message)
        .where(Message.session_id == session_id)
        .order_by(Message.created_at)
    )
    return msgs.scalars().all()


@router.get("", response_model=list[SessionResponse])
async def list_sessions(
    current_student: Student = Depends(get_current_student),
    db: AsyncSession = Depends(get_db),
    limit: int = 20,
):
    result = await db.execute(
        select(TutorSession)
        .where(
            TutorSession.student_id == current_student.id,
            TutorSession.messages.any(),
        )
        .order_by(TutorSession.last_active_at.desc())
        .limit(limit)
    )
    return result.scalars().all()
