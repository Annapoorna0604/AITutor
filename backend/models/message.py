from datetime import datetime
from sqlalchemy import Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from database import Base


class Message(Base):
    __tablename__ = "messages"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    session_id: Mapped[int] = mapped_column(Integer, ForeignKey("tutor_sessions.id", ondelete="CASCADE"), nullable=False)
    role: Mapped[str] = mapped_column(String(20), nullable=False)        # "user" | "assistant"
    content: Mapped[str] = mapped_column(Text, nullable=False)           # markdown text
    image_path: Mapped[str | None] = mapped_column(String(500), nullable=True)  # path to uploaded image
    agent_type: Mapped[str | None] = mapped_column(String(50), nullable=True)   # which agent responded
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    # Relationships
    session: Mapped["TutorSession"] = relationship(back_populates="messages")
