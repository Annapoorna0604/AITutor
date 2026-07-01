from datetime import datetime
from sqlalchemy import Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from database import Base


class TutorSession(Base):
    __tablename__ = "tutor_sessions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    student_id: Mapped[int] = mapped_column(Integer, ForeignKey("students.id", ondelete="CASCADE"), nullable=False)
    subject: Mapped[str | None] = mapped_column(String(50), nullable=True)   # "Math", "Physics", etc.
    topic: Mapped[str | None] = mapped_column(String(200), nullable=True)    # "Newton's Laws", etc.
    mode: Mapped[str] = mapped_column(String(30), default="chat")            # "chat" | "solve" | "practice"
    started_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    last_active_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    student: Mapped["Student"] = relationship(back_populates="sessions")
    messages: Mapped[list["Message"]] = relationship(back_populates="session", cascade="all, delete-orphan", order_by="Message.created_at")
    problem_attempts: Mapped[list["ProblemAttempt"]] = relationship(back_populates="session", cascade="all, delete-orphan")
