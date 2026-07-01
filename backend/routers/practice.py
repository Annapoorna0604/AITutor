import json

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from models.student import Student
from schemas.tutor import PracticeRequest, PracticeQuestion
from utils.dependencies import get_current_student
from utils.prompts import build_practice_generator_prompt
from providers.factory import get_provider
from utils.json_sanitize import sanitize_json_latex

router = APIRouter(prefix="/api/practice", tags=["practice"])


def extract_questions_robust(parsed_val) -> list:
    if isinstance(parsed_val, str):
        val_str = parsed_val.strip()
        if val_str.startswith("[") or val_str.startswith("{"):
            try:
                sanitized_val = sanitize_json_latex(val_str)
                parsed_val = json.loads(sanitized_val)
            except Exception:
                try:
                    parsed_val = json.loads(val_str)
                except Exception:
                    pass

    if isinstance(parsed_val, list):
        extracted = []
        for item in parsed_val:
            res = extract_questions_robust(item)
            if isinstance(res, list):
                extracted.extend(res)
            elif isinstance(res, dict):
                extracted.append(res)
        return extracted

    if isinstance(parsed_val, dict):
        if "question" in parsed_val:
            return [parsed_val]
        for val in parsed_val.values():
            res = extract_questions_robust(val)
            if res:
                return res
    return []


def normalize_question(q: dict, request_type: str, default_difficulty: str, default_topic: str) -> dict:
    t = q.get("type", "").lower()
    if not t:
        t = request_type
    elif t in ["mcq", "multiple_choice", "multiple-choice", "m.c.q.", "multiple choice"]:
        t = "mcq"
    elif "short" in t:
        t = "short_answer"
    elif "long" in t:
        t = "long_answer"
    else:
        t = request_type
    q["type"] = t

    if not q.get("difficulty"):
        q["difficulty"] = default_difficulty

    if not isinstance(q.get("marks"), int):
        try:
            q["marks"] = int(q["marks"])
        except Exception:
            q["marks"] = 1 if t == "mcq" else (2 if t == "short_answer" else 5)

    steps = q.get("solution_steps")
    if not steps:
        sol = q.get("solution") or q.get("correct_answer") or ""
        q["solution_steps"] = [sol] if isinstance(sol, str) else []
    elif isinstance(steps, str):
        q["solution_steps"] = [steps]
    elif isinstance(steps, list):
        q["solution_steps"] = [str(s) for s in steps]

    if not q.get("concept_tested"):
        q["concept_tested"] = q.get("concept") or default_topic

    if not q.get("source_hint"):
        q["source_hint"] = q.get("source") or "Practice problem"

    if t == "mcq":
        opts = q.get("options")
        if not opts:
            q["options"] = []
        elif isinstance(opts, list):
            q["options"] = [str(o) for o in opts]
        else:
            q["options"] = [str(opts)]
    else:
        q["options"] = None

    if "correct_answer" not in q:
        q["correct_answer"] = q.get("answer") or ""
    q["correct_answer"] = str(q["correct_answer"])

    return q


@router.post("", response_model=list[PracticeQuestion])
async def generate_practice(
    body: PracticeRequest,
    current_student: Student = Depends(get_current_student),
    db: AsyncSession = Depends(get_db),
):
    provider = get_provider()
    system = build_practice_generator_prompt(
        current_student.grade, current_student.board, body.subject, count=body.count, type=body.type
    )

    prompt = (
        f"Generate {body.count} {body.difficulty} {body.type} problems on the topic: '{body.topic}'."
    )

    import time
    start_time = time.time()
    try:
        raw = await provider.chat(
            messages=[{"role": "user", "content": prompt}],
            system_prompt=system,
        )
        duration = time.time() - start_time
        print(f"[AI INFO] Practice generation completed in {duration:.2f} seconds")
        cleaned = raw.strip().removeprefix("```json").removesuffix("```").strip()
        sanitized = sanitize_json_latex(cleaned)
        
        parsed = json.loads(sanitized)
        extracted = extract_questions_robust(parsed)
        
        normalized = [
            normalize_question(q, body.type, body.difficulty, body.topic) 
            for q in extracted
        ]

        questions = [PracticeQuestion(**q) for q in normalized[:body.count]]
        return questions

    except json.JSONDecodeError as de:
        print("JSON Decode Error in practice set generation!")
        print("RAW RESP:", repr(raw))
        print("CLEANED RESP:", repr(cleaned))
        raise HTTPException(500, f"AI returned invalid JSON: {str(de)}. Raw output: {raw[:150]}")
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(500, f"Failed to generate problems: {str(e)}")

