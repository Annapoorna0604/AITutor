from datetime import datetime, timedelta

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_

from database import get_db
from models.student import Student
from models.session import TutorSession
from models.problem_attempt import ProblemAttempt
from models.progress import ProgressSnapshot
from schemas.tutor import ProgressResponse, AttemptSubmit, AttemptResponse, BadgeSchema, RecommendationSchema
from utils.dependencies import get_current_student

router = APIRouter(prefix="/api/progress", tags=["progress"])

SYLLABUS = {
    "primary": {
        "Math": [
            "Addition & Subtraction", "Multiplication Tables", "Fractions & Decimals", 
            "Shapes & Symmetry", "Word Problems", "Place Value & Number Names", 
            "Measurement (Length & Weight)", "Time & Calendar", "Money Math", "Basic Patterns"
        ],
        "Physics": [
            "Light & Shadows", "Forces & Friction", "States of Matter", 
            "Sound & Vibration", "Simple Machines (Levers & Pulleys)", "Earth, Sun & Moon",
            "Magnetism Basics", "Heat Transfer Basics"
        ],
        "Chemistry": [
            "Water & Solutions", "Air & Atmosphere", "Properties of Materials", 
            "Recycling & Waste Management", "Physical vs Chemical Changes", "Natural & Synthetic Fibres"
        ],
        "Biology": [
            "Plants & Photosynthesis", "Animals & Habitats", "Human Body Organs", 
            "Food, Nutrition & Health", "Life Cycles of Animals", "Seed Germination", "Plant Adaptations"
        ],
    },
    "middle": {
        "Math": [
            "Integers & Decimals", "Ratios & Proportions", "Simple Equations", 
            "Basic Geometry (Angles & Triangles)", "Data Handling & Probability", 
            "Profit, Loss & Simple Interest", "Exponents & Powers", "Squares & Square Roots", 
            "Factorisation", "Mensuration (Area & Perimeter)"
        ],
        "Physics": [
            "Light (Reflection & Refraction)", "Electricity & Circuits", "Heat & Temperature Transfer", 
            "Force & Pressure", "Sound Propagation", "Friction & Drag", "Motion & Time", "Stars & Solar System"
        ],
        "Chemistry": [
            "Physical & Chemical Changes", "Acids, Bases & Salts", "Coal, Petroleum & Combustion", 
            "Synthetic Fibres & Plastics", "Metals & Non-metals", "Structure of the Atom", "Water Pollution"
        ],
        "Biology": [
            "Cell Structure & Functions", "Microorganisms: Friend & Foe", "Crop Production & Management", 
            "Conservation of Plants & Animals", "Animal Reproduction & Adolescence", "Respiration in Organisms"
        ],
    },
    "high": {
        "Math": [
            "Polynomials & Linear Equations", "Quadratic Equations", "Probability & Statistics", 
            "Arithmetic Progressions", "Surface Areas & Volumes", "Coordinate Geometry", 
            "Trigonometry & Applications", "Triangles & Circles Theorems", "Real Numbers"
        ],
        "Physics": [
            "Motion & Equations of Motion", "Force & Laws of Motion", "Gravitation & Kepler's Laws", 
            "Work, Energy & Power", "Electricity & Ohm's Law", "Magnetic Effects of Current", 
            "Light: Reflection & Refraction", "Human Eye & Colorful World"
        ],
        "Chemistry": [
            "Chemical Reactions & Equations", "Acids, Bases & Salts", "Metals & Non-metals", 
            "Carbon & Its Compounds", "Periodic Classification", "Atoms & Molecules (Mole Concept)",
            "Matter in Our Surroundings", "Is Matter Around Us Pure"
        ],
        "Biology": [
            "Life Processes (Nutrition & Respiration)", "Control & Coordination", "How do Organisms Reproduce", 
            "Heredity & Evolution", "Our Environment & Ecosystems", "Cell: Fundamental Unit of Life", 
            "Tissues (Plant & Animal)", "Diversity in Living Organisms"
        ],
    },
    "higher": {
        "Math": [
            "Sets, Relations & Functions", "Calculus (Limits & Differentiation)", "Integral Calculus", 
            "Matrices & Determinants", "Vectors & 3D Geometry", "Probability & Bayes Theorem", 
            "Permutations & Combinations", "Complex Numbers & Quadratic Equations", "Conic Sections"
        ],
        "Physics": [
            "Kinematics & Mechanics", "Rotational Dynamics", "Gravitation & Planetary Motion", 
            "Thermodynamics & Kinetic Theory", "Electrostatics & Coulomb's Law", "Current Electricity", 
            "Magnetic Effects & Magnetism", "Electromagnetic Induction & AC", "Optics & Wave Physics", "Modern Physics"
        ],
        "Chemistry": [
            "Atomic Structure & Periodic Table", "Chemical Bonding", "Thermodynamics & Thermochemistry", 
            "Equilibrium (Chemical & Ionic)", "Redox Reactions & Electrochemistry", "Chemical Kinetics", 
            "General Organic Chemistry (GOC)", "Hydrocarbons & Organic Synthesis", "Coordination Compounds"
        ],
        "Biology": [
            "Genetics & Molecular Basis", "Biotechnology & Applications", "Ecology & Environmental Issues", 
            "Plant Physiology", "Human Physiology", "Cell Cycle & Division", "Human Health & Diseases"
        ],
    }
}


def get_grade_category(grade: str) -> str:
    if not grade:
        return "high"
    g = grade.lower()
    if "kg" in g or "kindergarten" in g:
        return "primary"
        
    import re
    numbers = re.findall(r"\d+", g)
    if numbers:
        num = int(numbers[0])
        if 1 <= num <= 5:
            return "primary"
        if 6 <= num <= 8:
            return "middle"
        if 9 <= num <= 10:
            return "high"
        if 11 <= num <= 12:
            return "higher"
            
    if any(x in g for x in ["jee", "cet", "neet", "aspirant", "higher"]):
        return "higher"
    if any(x in g for x in ["primary", "elementary"]):
        return "primary"
    if any(x in g for x in ["middle", "junior"]):
        return "middle"
    if "high" in g:
        return "high"
    return "high"


@router.get("", response_model=ProgressResponse)
async def get_progress(
    current_student: Student = Depends(get_current_student),
    db: AsyncSession = Depends(get_db),
):
    sid = current_student.id

    # Total problems
    total_q = await db.execute(
        select(func.count(ProblemAttempt.id)).where(ProblemAttempt.student_id == sid)
    )
    total_problems = total_q.scalar() or 0

    # Total sessions (count sessions with at least one message OR attempt)
    total_s = await db.execute(
        select(func.count(TutorSession.id)).where(
            TutorSession.student_id == sid,
            or_(
                TutorSession.messages.any(),
                TutorSession.problem_attempts.any(),
            )
        )
    )
    total_sessions = total_s.scalar() or 0

    # Streak: count consecutive days with at least one session
    streak = await _calculate_streak(db, sid)

    # Per-subject stats from progress_snapshots
    snaps_result = await db.execute(
        select(ProgressSnapshot).where(ProgressSnapshot.student_id == sid)
    )
    snaps = snaps_result.scalars().all()
    subjects = [
        {
            "subject": s.subject,
            "topic": s.topic,
            "problems_solved": s.problems_solved,
            "avg_score": round(s.avg_score, 2),
            "last_practiced": s.last_practiced.isoformat(),
        }
        for s in snaps
    ]

    # Calculate Badges dynamically
    badges = []
    
    # 1. Streak Badges
    if streak >= 7:
        badges.append(BadgeSchema(id="streak_7", name="Weekly Warrior", desc="Maintain a 7-day study streak", icon="🔥"))
    elif streak >= 3:
        badges.append(BadgeSchema(id="streak_3", name="Consistency Catalyst", desc="Maintain a 3-day study streak", icon="⚡"))
        
    # 2. Perfect Score Badge
    perfect_q = await db.execute(
        select(func.count(ProblemAttempt.id)).where(
            ProblemAttempt.student_id == sid,
            ProblemAttempt.score == 1.0
        )
    )
    if (perfect_q.scalar() or 0) > 0:
        badges.append(BadgeSchema(id="perfect_score", name="Bullseye", desc="Resolve a practice set with 100% accuracy", icon="🎯"))

    # 3. Problem Solver Badges
    if total_problems >= 10:
        badges.append(BadgeSchema(id="solve_10", name="Knowledge Collector", desc="Solve 10 practice problems", icon="📚"))
    elif total_problems >= 1:
        badges.append(BadgeSchema(id="solve_1", name="First Steps", desc="Solve your first practice problem", icon="🌱"))

    # 4. Socratic Learner Badge (3+ active guided solve sessions)
    solve_q = await db.execute(
        select(func.count(TutorSession.id)).where(
            TutorSession.student_id == sid,
            TutorSession.mode == "solve",
            TutorSession.messages.any()
        )
    )
    if (solve_q.scalar() or 0) >= 3:
        badges.append(BadgeSchema(id="socratic_3", name="Deep Thinker", desc="Complete 3 Socratic guided problem sessions", icon="💡"))

    # Calculate Weakness and Syllabus recommendations
    recommendations = []
    
    # Flag weaknesses from snapshots
    for s in snaps:
        if s.problems_solved > 0 and s.avg_score < 0.75:
            recommendations.append(
                RecommendationSchema(
                    type="weakness",
                    subject=s.subject,
                    topic=s.topic,
                    reason=f"Your average score is {round(s.avg_score * 100)}%. We recommend practicing this focus area to master the concepts!"
                )
            )

    # Offer next syllabus topics
    category = get_grade_category(current_student.grade)
    grade_syllabus = SYLLABUS.get(category, SYLLABUS["high"])
    
    practiced_pairs = {(s.subject, s.topic) for s in snaps}
    syllabus_recs = []
    
    for subject in (current_student.subjects or []):
        topics = grade_syllabus.get(subject, [])
        for topic in topics:
            if (subject, topic) not in practiced_pairs:
                syllabus_recs.append(
                    RecommendationSchema(
                        type="syllabus",
                        subject=subject,
                        topic=topic,
                        reason=f"Recommended syllabus topic for Class {current_student.grade} - click to start a practice set!"
                    )
                )

    recommendations.extend(syllabus_recs[:3])

    return ProgressResponse(
        student_id=sid,
        total_problems=total_problems,
        total_sessions=total_sessions,
        streak_days=streak,
        subjects=subjects,
        badges=badges,
        recommendations=recommendations,
    )


@router.post("/attempt", response_model=AttemptResponse)
async def submit_attempt(
    body: AttemptSubmit,
    current_student: Student = Depends(get_current_student),
    db: AsyncSession = Depends(get_db),
):
    score = (body.steps_correct / body.steps_total) if body.steps_total > 0 else None

    attempt = ProblemAttempt(
        session_id=body.session_id,
        student_id=current_student.id,
        problem_text=body.problem_text,
        subject=body.subject,
        topic=body.topic,
        difficulty=body.difficulty,
        steps_total=body.steps_total,
        steps_correct=body.steps_correct,
        hints_used=body.hints_used,
        completed=body.completed,
        score=score,
    )
    db.add(attempt)

    # Upsert progress snapshot
    snap_result = await db.execute(
        select(ProgressSnapshot).where(
            ProgressSnapshot.student_id == current_student.id,
            ProgressSnapshot.subject == body.subject,
            ProgressSnapshot.topic == (body.topic or "General"),
        )
    )
    snap = snap_result.scalar_one_or_none()
    if snap:
        snap.problems_solved += 1
        if score is not None:
            snap.avg_score = (snap.avg_score * (snap.problems_solved - 1) + score) / snap.problems_solved
        snap.last_practiced = datetime.utcnow()
    else:
        db.add(ProgressSnapshot(
            student_id=current_student.id,
            subject=body.subject,
            topic=body.topic or "General",
            problems_solved=1,
            avg_score=score or 0.0,
        ))

    await db.commit()
    await db.refresh(attempt)

    feedback = _feedback(score, body.hints_used)
    return AttemptResponse(id=attempt.id, score=score, feedback=feedback)


async def _calculate_streak(db: AsyncSession, student_id: int) -> int:
    """Count consecutive days (ending today) with at least one session containing messages or attempts."""
    result = await db.execute(
        select(func.date(TutorSession.started_at))
        .where(
            TutorSession.student_id == student_id,
            or_(
                TutorSession.messages.any(),
                TutorSession.problem_attempts.any(),
            )
        )
        .distinct()
        .order_by(func.date(TutorSession.started_at).desc())
    )
    dates = [row[0] for row in result.fetchall()]
    if not dates:
        return 0

    streak = 0
    today = datetime.utcnow().date()
    for i, d in enumerate(dates):
        expected = today - timedelta(days=i)
        if str(d) == str(expected):
            streak += 1
        else:
            break
    return streak


def _feedback(score: float | None, hints: int) -> str:
    if score is None:
        return "Problem recorded."
    if score >= 0.9 and hints == 0:
        return "Excellent! Solved it independently with no hints. 🌟"
    if score >= 0.8:
        return "Great work! You got most steps right."
    if score >= 0.5:
        return "Good effort! Review the steps you missed and try again."
    return "Keep practising — every attempt builds understanding!"
