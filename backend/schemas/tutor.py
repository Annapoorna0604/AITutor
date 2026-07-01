from pydantic import BaseModel
from datetime import datetime


# ── Session ──────────────────────────────────────────────────────

class SessionCreate(BaseModel):
    subject: str | None = None
    topic: str | None = None
    mode: str = "chat"   # "chat" | "solve" | "practice"


class SessionResponse(BaseModel):
    id: int
    student_id: int
    subject: str | None
    topic: str | None
    mode: str
    started_at: datetime
    last_active_at: datetime

    class Config:
        from_attributes = True


# ── Chat ─────────────────────────────────────────────────────────

class ChatRequest(BaseModel):
    session_id: int
    message: str
    subject: str | None = None   # override if known
    image_id: str | None = None  # returned from /api/upload
    mode: str = "chat"           # "chat" | "solve" | "practice"


class MessageResponse(BaseModel):
    id: int
    session_id: int
    role: str
    content: str
    image_path: str | None
    agent_type: str | None
    created_at: datetime

    class Config:
        from_attributes = True


# ── Upload ───────────────────────────────────────────────────────

class UploadResponse(BaseModel):
    image_id: str       # filename stem — passed back in ChatRequest
    file_path: str
    preview_url: str    # served by /api/uploads/{session_id}/{filename}


# ── Practice ─────────────────────────────────────────────────────

class PracticeRequest(BaseModel):
    session_id: int
    subject: str
    topic: str
    difficulty: str = "medium"   # "easy" | "medium" | "hard"
    type: str = "mcq"            # "mcq" | "short_answer" | "long_answer"
    count: int = 5               # number of problems to generate


class PracticeQuestion(BaseModel):
    question: str
    type: str
    options: list[str] | None = None
    correct_answer: str
    difficulty: str
    marks: int
    solution_steps: list[str]
    concept_tested: str
    source_hint: str


# ── Problem Attempt ───────────────────────────────────────────────

class AttemptSubmit(BaseModel):
    session_id: int
    problem_text: str
    subject: str
    topic: str | None = None
    difficulty: str | None = None
    steps_total: int = 0
    steps_correct: int = 0
    hints_used: int = 0
    completed: bool = False


class AttemptResponse(BaseModel):
    id: int
    score: float | None
    feedback: str

    class Config:
        from_attributes = True


# ── Progress ─────────────────────────────────────────────────────

class BadgeSchema(BaseModel):
    id: str
    name: str
    desc: str
    icon: str


class RecommendationSchema(BaseModel):
    type: str  # "weakness" | "syllabus"
    subject: str
    topic: str
    reason: str


class ProgressResponse(BaseModel):
    student_id: int
    total_problems: int
    total_sessions: int
    streak_days: int
    subjects: list[dict]   # [{subject, problems_solved, avg_score, last_practiced}]
    badges: list[BadgeSchema] = []
    recommendations: list[RecommendationSchema] = []
