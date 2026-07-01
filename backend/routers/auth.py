from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Response, Request, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_

from database import get_db
from models.student import Student
from models.refresh_token import RefreshToken
from schemas.auth import RegisterRequest, LoginRequest, TokenResponse, StudentProfileResponse
from utils.auth import (
    hash_password, verify_password,
    create_access_token,
    generate_refresh_token, hash_refresh_token, refresh_token_expiry,
)
from utils.dependencies import get_current_student
from config import get_settings

settings = get_settings()
router = APIRouter(prefix="/api/auth", tags=["auth"])

REFRESH_COOKIE = "refresh_token"
COOKIE_MAX_AGE = settings.refresh_token_expire_days * 24 * 3600


def _set_refresh_cookie(response: Response, raw_token: str):
    response.set_cookie(
        key=REFRESH_COOKIE,
        value=raw_token,
        httponly=True,
        secure=False,          # set True in production (HTTPS)
        samesite="lax",
        max_age=COOKIE_MAX_AGE,
        path="/api/auth",
    )


def _clear_refresh_cookie(response: Response):
    response.delete_cookie(key=REFRESH_COOKIE, path="/api/auth")


# ── Register ─────────────────────────────────────────────────────

@router.post("/register", response_model=TokenResponse, status_code=201)
async def register(body: RegisterRequest, response: Response, db: AsyncSession = Depends(get_db)):
    # Check uniqueness
    existing = await db.execute(
        select(Student).where(or_(Student.username == body.username, Student.email == body.email))
    )
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Username or email already taken")

    import secrets as _s
    student = Student(
        name=body.name,
        username=body.username,
        email=body.email,
        password_hash=hash_password(body.password),
        grade=body.grade,
        board=body.board,
        subjects=body.subjects,
        avatar_seed=_s.token_hex(4),
    )
    db.add(student)
    await db.flush()   # get student.id

    raw_token, token_hash = generate_refresh_token()
    db.add(RefreshToken(
        student_id=student.id,
        token_hash=token_hash,
        expires_at=refresh_token_expiry(),
    ))
    await db.commit()

    _set_refresh_cookie(response, raw_token)
    access = create_access_token({"sub": str(student.id)})
    return TokenResponse(access_token=access, student_id=student.id, name=student.name)


# ── Login ─────────────────────────────────────────────────────────

@router.post("/login", response_model=TokenResponse)
async def login(body: LoginRequest, response: Response, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Student).where(
            or_(Student.username == body.username_or_email, Student.email == body.username_or_email)
        )
    )
    student = result.scalar_one_or_none()

    if not student or not student.password_hash or not verify_password(body.password, student.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    if not student.is_active:
        raise HTTPException(status_code=403, detail="Account is disabled")

    raw_token, token_hash = generate_refresh_token()
    db.add(RefreshToken(
        student_id=student.id,
        token_hash=token_hash,
        expires_at=refresh_token_expiry(),
    ))
    await db.commit()

    _set_refresh_cookie(response, raw_token)
    access = create_access_token({"sub": str(student.id)})
    return TokenResponse(access_token=access, student_id=student.id, name=student.name)


# ── Refresh ───────────────────────────────────────────────────────

@router.post("/refresh", response_model=TokenResponse)
async def refresh(request: Request, response: Response, db: AsyncSession = Depends(get_db)):
    raw_token = request.cookies.get(REFRESH_COOKIE)
    if not raw_token:
        raise HTTPException(status_code=401, detail="No refresh token")

    token_hash = hash_refresh_token(raw_token)
    result = await db.execute(
        select(RefreshToken).where(
            RefreshToken.token_hash == token_hash,
            RefreshToken.revoked == False,
            RefreshToken.expires_at > datetime.utcnow(),
        )
    )
    db_token = result.scalar_one_or_none()
    if not db_token:
        raise HTTPException(status_code=401, detail="Invalid or expired refresh token")

    student = await db.get(Student, db_token.student_id)
    if not student or not student.is_active:
        raise HTTPException(status_code=401, detail="Student not found")

    # Rotate refresh token
    db_token.revoked = True
    raw_new, hash_new = generate_refresh_token()
    db.add(RefreshToken(
        student_id=student.id,
        token_hash=hash_new,
        expires_at=refresh_token_expiry(),
    ))
    await db.commit()

    _set_refresh_cookie(response, raw_new)
    access = create_access_token({"sub": str(student.id)})
    return TokenResponse(access_token=access, student_id=student.id, name=student.name)


# ── Logout ────────────────────────────────────────────────────────

@router.post("/logout", status_code=204)
async def logout(request: Request, response: Response, db: AsyncSession = Depends(get_db)):
    raw_token = request.cookies.get(REFRESH_COOKIE)
    if raw_token:
        token_hash = hash_refresh_token(raw_token)
        result = await db.execute(select(RefreshToken).where(RefreshToken.token_hash == token_hash))
        db_token = result.scalar_one_or_none()
        if db_token:
            db_token.revoked = True
            await db.commit()
    _clear_refresh_cookie(response)


# ── Me ────────────────────────────────────────────────────────────

@router.get("/me", response_model=StudentProfileResponse)
async def me(current_student: Student = Depends(get_current_student)):
    return current_student
