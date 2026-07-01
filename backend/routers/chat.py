from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from database import get_db
from models.student import Student
from models.session import TutorSession
from models.message import Message
from schemas.tutor import ChatRequest
from agents.orchestrator import orchestrator
from utils.dependencies import get_current_student
from utils.image import load_image_as_b64

router = APIRouter(prefix="/api/chat", tags=["chat"])


@router.post("")
async def chat(
    body: ChatRequest,
    current_student: Student = Depends(get_current_student),
    db: AsyncSession = Depends(get_db),
):
    # Verify session belongs to student
    result = await db.execute(
        select(TutorSession).where(
            TutorSession.id == body.session_id,
            TutorSession.student_id == current_student.id,
        )
    )
    session = result.scalar_one_or_none()
    if not session:
        raise HTTPException(404, "Session not found")

    # Load conversation history (last 20 messages for context)
    msgs_result = await db.execute(
        select(Message)
        .where(Message.session_id == body.session_id)
        .order_by(Message.created_at.desc())
        .limit(20)
    )
    history_msgs = msgs_result.scalars().all()
    history_msgs.reverse()  # Restore chronological order
    history = [
        {"role": m.role, "content": m.content}
        for m in history_msgs
    ]

    # Resolve image if provided
    image_b64 = None
    image_mime = "image/jpeg"
    image_path = None

    if body.image_id:
        from pathlib import Path
        from config import get_settings
        settings = get_settings()
        candidate = Path(settings.upload_dir) / str(body.session_id) / f"{body.image_id}.jpg"
        if candidate.exists():
            image_b64, image_mime = load_image_as_b64(str(candidate))
            image_path = str(candidate)

    # Save user message to DB
    user_msg = Message(
        session_id=body.session_id,
        role="user",
        content=body.message,
        image_path=image_path,
    )
    db.add(user_msg)

    # Update session last_active
    session.last_active_at = datetime.now(timezone.utc)
    await db.commit()

    # Stream response
    full_response = []
    agent_type = "chat"

    async def event_stream():
        nonlocal agent_type
        try:
            async for token in orchestrator.stream(
                message=body.message,
                history=history,
                grade=current_student.grade,
                board=current_student.board,
                subjects=current_student.subjects,
                subject_override=body.subject,
                mode=body.mode,
                image_b64=image_b64,
                image_mime=image_mime,
            ):
                # Intercept metadata token at the end
                if token.startswith("\n__META__"):
                    import json
                    try:
                        meta = json.loads(token.replace("\n__META__", ""))
                        agent_type = meta.get("agent", "chat")
                        # Update session topic/subject if detected
                        if meta.get("subject"):
                            session.subject = meta["subject"]
                        if meta.get("topic"):
                            session.topic = meta["topic"]
                    except Exception:
                        pass
                    # Save assistant message to DB
                    assistant_content = "".join(full_response)
                    if assistant_content:
                        db.add(Message(
                            session_id=body.session_id,
                            role="assistant",
                            content=assistant_content,
                            agent_type=agent_type,
                        ))
                        import asyncio
                        asyncio.create_task(db.commit())
                    yield "data: [DONE]\n\n"
                else:
                    full_response.append(token)
                    # Escape newlines for SSE
                    escaped = token.replace("\n", "\\n")
                    yield f"data: {escaped}\n\n"

        except Exception as e:
            yield f"data: [ERROR] {str(e)}\n\n"
            yield "data: [DONE]\n\n"

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )
