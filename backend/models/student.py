from datetime import datetime
from sqlalchemy import Integer, String, Boolean, DateTime, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from database import Base


class Student(Base):
    __tablename__ = "students"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    username: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    password_hash: Mapped[str | None] = mapped_column(String(255), nullable=True)  # null = Google only (Phase 2)
    grade: Mapped[str] = mapped_column(String(20), nullable=False)   # "Class 11", "KG", etc.
    board: Mapped[str] = mapped_column(String(20), nullable=False)   # "CBSE", "ICSE", "JEE", "CET", "State"
    subjects: Mapped[list] = mapped_column(JSON, nullable=False, default=list)  # ["Math", "Physics", ...]
    avatar_seed: Mapped[str | None] = mapped_column(String(50), nullable=True)  # for generated avatar colour
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    refresh_tokens: Mapped[list["RefreshToken"]] = relationship(back_populates="student", cascade="all, delete-orphan")
    sessions: Mapped[list["TutorSession"]] = relationship(back_populates="student", cascade="all, delete-orphan")
    problem_attempts: Mapped[list["ProblemAttempt"]] = relationship(back_populates="student", cascade="all, delete-orphan")
    progress_snapshots: Mapped[list["ProgressSnapshot"]] = relationship(back_populates="student", cascade="all, delete-orphan")
