from pydantic import BaseModel, EmailStr, field_validator
import re


class RegisterRequest(BaseModel):
    name: str
    username: str
    email: EmailStr
    password: str
    grade: str
    board: str
    subjects: list[str]

    @field_validator("username")
    @classmethod
    def username_valid(cls, v: str) -> str:
        v = v.strip().lower()
        if not re.match(r"^[a-z0-9_]{3,30}$", v):
            raise ValueError("Username must be 3–30 characters: letters, numbers, underscores only")
        return v

    @field_validator("password")
    @classmethod
    def password_strength(cls, v: str) -> str:
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters")
        return v

    @field_validator("subjects")
    @classmethod
    def subjects_valid(cls, v: list[str]) -> list[str]:
        allowed = {"Math", "Physics", "Chemistry", "Biology"}
        invalid = set(v) - allowed
        if invalid:
            raise ValueError(f"Invalid subjects: {invalid}. Choose from {allowed}")
        if not v:
            raise ValueError("At least one subject required")
        return v


class LoginRequest(BaseModel):
    username_or_email: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    student_id: int
    name: str


class StudentProfileResponse(BaseModel):
    id: int
    name: str
    username: str
    email: str
    grade: str
    board: str
    subjects: list[str]
    avatar_seed: str | None

    class Config:
        from_attributes = True
