from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from schemas import AcademicPredictionInput
from services.prediction_service import predict_academic_performance
from sqlalchemy.orm import Session
from database import get_db
from models import Student, Subject, Skill, Project, Certification, Task
from models import (
    Student,
    Subject,
    Skill,
    Project,
    Certification,
    Task,
    PredictionHistory
)
import hashlib
import secrets
import hmac

from database import engine, Base, get_db
from models import (
    Student,
    Subject,
    Skill,
    Project,
    Certification,
    Task,
)

from schemas import (
    StudentCreate,
    StudentResponse,
    LoginRequest,
    SubjectCreate,
    SubjectResponse,
    SkillCreate,
    SkillResponse,
    ProjectCreate,
    ProjectResponse,
    CertificationCreate,
    CertificationResponse,
    TaskCreate,
    TaskResponse,
    StudentUpdate,
)

from agents.academic_agent import analyze_academic_performance
from agents.career_agent import analyze_career_profile
from agents.study_planner_agent import create_study_plan
from agents.project_agent import recommend_projects
from agents.opportunity_agent import find_opportunities
from agents.progress_critic_agent import analyze_progress
from agents.orchestrator import orchestrate_agents
from agents.decision_engine import generate_daily_decisions


# ============================================================
# DATABASE
# ============================================================

Base.metadata.create_all(bind=engine)


# ============================================================
# FASTAPI APP
# ============================================================

app = FastAPI(
    title="Smart Academic Twin API",
    description="Multi-Agent AI System for Personalized Academic and Career Planning",
    version="1.0.0",
)


# ============================================================
# CORS
# ============================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================
# PASSWORD HASHING
# ============================================================

def hash_password(password: str):
    """
    Securely hash a password using PBKDF2-HMAC-SHA256.
    """

    salt = secrets.token_bytes(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        100000,
    )

    return (
        salt.hex()
        + ":"
        + password_hash.hex()
    )


def verify_password(
    password: str,
    stored_password: str
):
    """
    Verify a password against the stored hash.
    """

    try:
        salt_hex, hash_hex = stored_password.split(":")

        salt = bytes.fromhex(salt_hex)

        password_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt,
            100000,
        )

        return hmac.compare_digest(
            password_hash.hex(),
            hash_hex,
        )

    except (ValueError, TypeError):
        return False


# ============================================================
# HOME
# ============================================================

@app.get("/")
def home():
    return {
        "message": "Smart Academic Twin API is running"
    }


# ============================================================
# STUDENT REGISTRATION
# ============================================================

@app.post(
    "/students",
    response_model=StudentResponse
)
def create_student(
    student: StudentCreate,
    db: Session = Depends(get_db)
):

    existing_student = (
        db.query(Student)
        .filter(Student.email == student.email)
        .first()
    )

    if existing_student:
        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )

    hashed_password = hash_password(
        student.password
    )

    new_student = Student(
        name=student.name,
        email=student.email,
        branch=student.branch,
        semester=student.semester,
        cgpa=student.cgpa,
        career_goal=student.career_goal,
        password_hash=hashed_password,
    )

    db.add(new_student)
    db.commit()
    db.refresh(new_student)

    return new_student


# ============================================================
# GET STUDENT
# ============================================================

@app.get(
    "/students/{student_id}",
    response_model=StudentResponse
)
def get_student(
    student_id: int,
    db: Session = Depends(get_db)
):

    student = (
        db.query(Student)
        .filter(Student.student_id == student_id)
        .first()
    )

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    return student


# ============================================================
# LOGIN
# ============================================================

@app.post("/login")
def login_student(
    login: LoginRequest,
    db: Session = Depends(get_db)
):

    student = (
        db.query(Student)
        .filter(Student.email == login.email)
        .first()
    )

    if not student:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    if not student.password_hash:
        raise HTTPException(
            status_code=401,
            detail="Account password is not configured"
        )

    if not verify_password(
        login.password,
        student.password_hash
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    return {
        "message": "Login successful",
        "student_id": student.student_id,
        "student_name": student.name,
    }


# ============================================================
# SUBJECT
# ============================================================

@app.post(
    "/subjects",
    response_model=SubjectResponse
)
def create_subject(
    subject: SubjectCreate,
    db: Session = Depends(get_db)
):

    student = (
        db.query(Student)
        .filter(Student.student_id == subject.student_id)
        .first()
    )

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    new_subject = Subject(
        student_id=subject.student_id,
        subject_name=subject.subject_name,
        marks=subject.marks,
        attendance=subject.attendance,
    )

    db.add(new_subject)
    db.commit()
    db.refresh(new_subject)

    return new_subject


# ============================================================
# SKILL
# ============================================================

@app.post(
    "/skills",
    response_model=SkillResponse
)
def create_skill(
    skill: SkillCreate,
    db: Session = Depends(get_db)
):

    student = (
        db.query(Student)
        .filter(Student.student_id == skill.student_id)
        .first()
    )

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    new_skill = Skill(
        student_id=skill.student_id,
        skill_name=skill.skill_name,
        skill_level=skill.skill_level,
    )

    db.add(new_skill)
    db.commit()
    db.refresh(new_skill)

    return new_skill


# ============================================================
# PROJECT
# ============================================================

@app.post(
    "/projects",
    response_model=ProjectResponse
)
def create_project(
    project: ProjectCreate,
    db: Session = Depends(get_db)
):

    student = (
        db.query(Student)
        .filter(Student.student_id == project.student_id)
        .first()
    )

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    new_project = Project(
        student_id=project.student_id,
        project_name=project.project_name,
        technology=project.technology,
        status=project.status,
        description=project.description,
    )

    db.add(new_project)
    db.commit()
    db.refresh(new_project)

    return new_project


# ============================================================
# CERTIFICATION
# ============================================================

@app.post(
    "/certifications",
    response_model=CertificationResponse
)
def create_certification(
    certification: CertificationCreate,
    db: Session = Depends(get_db)
):

    student = (
        db.query(Student)
        .filter(
            Student.student_id
            == certification.student_id
        )
        .first()
    )

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    new_certification = Certification(
        student_id=certification.student_id,
        certification_name=(
            certification.certification_name
        ),
        provider=certification.provider,
        status=certification.status,
        completion_date=(
            certification.completion_date
        ),
    )

    db.add(new_certification)
    db.commit()
    db.refresh(new_certification)

    return new_certification


# ============================================================
# TASK
# ============================================================

@app.post(
    "/tasks",
    response_model=TaskResponse
)
def create_task(
    task: TaskCreate,
    db: Session = Depends(get_db)
):

    student = (
        db.query(Student)
        .filter(Student.student_id == task.student_id)
        .first()
    )

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    new_task = Task(
        student_id=task.student_id,
        task_name=task.task_name,
        category=task.category,
        deadline=task.deadline,
        priority=task.priority,
        status=task.status,
    )

    db.add(new_task)
    db.commit()
    db.refresh(new_task)

    return new_task


# ============================================================
# ACADEMIC AGENT
# ============================================================

@app.get("/agents/academic/{student_id}")
def academic_agent(
    student_id: int,
    db: Session = Depends(get_db)
):

    student = (
        db.query(Student)
        .filter(Student.student_id == student_id)
        .first()
    )

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    subjects = (
        db.query(Subject)
        .filter(
            Subject.student_id == student_id
        )
        .all()
    )

    return analyze_academic_performance(
        subjects
    )


# ============================================================
# CAREER AGENT
# ============================================================

@app.get("/agents/career/{student_id}")
def career_agent(
    student_id: int,
    db: Session = Depends(get_db)
):

    student = (
        db.query(Student)
        .filter(Student.student_id == student_id)
        .first()
    )

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    skills = (
        db.query(Skill)
        .filter(
            Skill.student_id == student_id
        )
        .all()
    )

    projects = (
        db.query(Project)
        .filter(
            Project.student_id == student_id
        )
        .all()
    )

    certifications = (
        db.query(Certification)
        .filter(
            Certification.student_id
            == student_id
        )
        .all()
    )

    return analyze_career_profile(
        student,
        skills,
        projects,
        certifications,
    )


# ============================================================
# STUDY PLANNER AGENT
# ============================================================

@app.get("/agents/study-planner/{student_id}")
def study_planner_agent(
    student_id: int,
    db: Session = Depends(get_db)
):

    student = (
        db.query(Student)
        .filter(Student.student_id == student_id)
        .first()
    )

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    subjects = (
        db.query(Subject)
        .filter(
            Subject.student_id == student_id
        )
        .all()
    )

    tasks = (
        db.query(Task)
        .filter(
            Task.student_id == student_id
        )
        .all()
    )

    return create_study_plan(
        subjects,
        tasks
    )


# ============================================================
# PROJECT AGENT
# ============================================================

@app.get("/agents/project/{student_id}")
def project_agent(
    student_id: int,
    db: Session = Depends(get_db)
):

    student = (
        db.query(Student)
        .filter(Student.student_id == student_id)
        .first()
    )

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    skills = (
        db.query(Skill)
        .filter(
            Skill.student_id == student_id
        )
        .all()
    )

    projects = (
        db.query(Project)
        .filter(
            Project.student_id == student_id
        )
        .all()
    )

    return recommend_projects(
        student,
        skills,
        projects
    )


# ============================================================
# OPPORTUNITY AGENT
# ============================================================

@app.get("/agents/opportunity/{student_id}")
def opportunity_agent(
    student_id: int,
    db: Session = Depends(get_db)
):

    student = (
        db.query(Student)
        .filter(Student.student_id == student_id)
        .first()
    )

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    skills = (
        db.query(Skill)
        .filter(
            Skill.student_id == student_id
        )
        .all()
    )

    projects = (
        db.query(Project)
        .filter(
            Project.student_id == student_id
        )
        .all()
    )

    return find_opportunities(
        student,
        skills,
        projects
    )


# ============================================================
# PROGRESS CRITIC AGENT
# ============================================================

@app.get("/agents/progress/{student_id}")
def progress_agent(
    student_id: int,
    db: Session = Depends(get_db)
):

    student = (
        db.query(Student)
        .filter(Student.student_id == student_id)
        .first()
    )

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    subjects = (
        db.query(Subject)
        .filter(
            Subject.student_id == student_id
        )
        .all()
    )

    tasks = (
        db.query(Task)
        .filter(
            Task.student_id == student_id
        )
        .all()
    )

    skills = (
        db.query(Skill)
        .filter(
            Skill.student_id == student_id
        )
        .all()
    )

    projects = (
        db.query(Project)
        .filter(
            Project.student_id == student_id
        )
        .all()
    )

    certifications = (
        db.query(Certification)
        .filter(
            Certification.student_id
            == student_id
        )
        .all()
    )

    return analyze_progress(
        subjects,
        tasks,
        skills,
        projects,
        certifications,
    )


# ============================================================
# COMPLETE DASHBOARD
# ============================================================

@app.get("/agents/dashboard/{student_id}")
def complete_dashboard(
    student_id: int,
    db: Session = Depends(get_db)
):

    # --------------------------------------------------------
    # GET STUDENT
    # --------------------------------------------------------

    student = (
        db.query(Student)
        .filter(Student.student_id == student_id)
        .first()
    )

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    # --------------------------------------------------------
    # GET ALL STUDENT DATA
    # --------------------------------------------------------

    subjects = (
        db.query(Subject)
        .filter(
            Subject.student_id == student_id
        )
        .all()
    )

    skills = (
        db.query(Skill)
        .filter(
            Skill.student_id == student_id
        )
        .all()
    )

    projects = (
        db.query(Project)
        .filter(
            Project.student_id == student_id
        )
        .all()
    )

    certifications = (
        db.query(Certification)
        .filter(
            Certification.student_id
            == student_id
        )
        .all()
    )

    tasks = (
        db.query(Task)
        .filter(
            Task.student_id == student_id
        )
        .all()
    )

    # --------------------------------------------------------
    # RUN ACADEMIC AGENT
    # --------------------------------------------------------

    academic_result = (
        analyze_academic_performance(
            subjects
        )
    )

    # --------------------------------------------------------
    # RUN CAREER AGENT
    # --------------------------------------------------------

    career_result = (
        analyze_career_profile(
            student,
            skills,
            projects,
            certifications,
        )
    )

    # --------------------------------------------------------
    # RUN STUDY PLANNER AGENT
    # --------------------------------------------------------

    study_plan_result = (
        create_study_plan(
            subjects,
            tasks
        )
    )

    # --------------------------------------------------------
    # RUN PROJECT AGENT
    # --------------------------------------------------------

    project_result = (
        recommend_projects(
            student,
            skills,
            projects
        )
    )

    # --------------------------------------------------------
    # RUN OPPORTUNITY AGENT
    # --------------------------------------------------------

    opportunity_result = (
        find_opportunities(
            student,
            skills,
            projects
        )
    )

    # --------------------------------------------------------
    # RUN PROGRESS CRITIC AGENT
    # --------------------------------------------------------

    progress_result = (
        analyze_progress(
            subjects,
            tasks,
            skills,
            projects,
            certifications,
        )
    )

    # --------------------------------------------------------
    # ORCHESTRATOR
    # --------------------------------------------------------

    agent_results = orchestrate_agents(
        academic_result,
        career_result,
        study_plan_result,
        project_result,
        opportunity_result,
        progress_result,
    )

    # Make the Study Planner result directly available to the frontend.
    # This preserves all existing orchestrator output.
    if isinstance(agent_results, dict):
        agent_results["study_plan"] = study_plan_result
    else:
        agent_results = {
            "orchestrator_result": agent_results,
            "study_plan": study_plan_result,
        }

    # --------------------------------------------------------
    # DECISION ENGINE
    # --------------------------------------------------------

    daily_decisions = (
        generate_daily_decisions(
            academic_result,
            career_result,
            study_plan_result,
            project_result,
            opportunity_result,
            progress_result,
        )
    )

    # --------------------------------------------------------
    # FINAL DASHBOARD RESPONSE
    # --------------------------------------------------------

    return {
        "student_id": student.student_id,
        "student_name": student.name,
        "student_profile": {
            "name": student.name,
            "email": student.email,
            "branch": student.branch,
            "semester": student.semester,
            "cgpa": student.cgpa,
            "career_goal": student.career_goal,
        },
        "agent_results": agent_results,
        "what_should_i_do_today": daily_decisions,
    }
# ============================================================
# UPDATE STUDENT PROFILE
# ============================================================

@app.put("/students/{student_id}")
def update_student(
    student_id: int,
    student_data: StudentUpdate,
    db: Session = Depends(get_db)
):
    student = db.query(Student).filter(
        Student.student_id == student_id
    ).first()

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    updates = student_data.dict(exclude_unset=True)

    for field, value in updates.items():
        setattr(student, field, value)

    db.commit()
    db.refresh(student)

    return {
        "message": "Student profile updated successfully",
        "student": {
            "student_id": student.student_id,
            "name": student.name,
            "branch": student.branch,
            "semester": student.semester,
            "cgpa": student.cgpa,
            "career_goal": student.career_goal
        }
    }
# ============================================================
# GET COMPLETE STUDENT DATA
# ============================================================

@app.get("/students/{student_id}/data")
def get_student_data(
    student_id: int,
    db: Session = Depends(get_db)
):
    student = db.query(Student).filter(
        Student.student_id == student_id
    ).first()

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    subjects = db.query(Subject).filter(
        Subject.student_id == student_id
    ).all()

    skills = db.query(Skill).filter(
        Skill.student_id == student_id
    ).all()

    projects = db.query(Project).filter(
        Project.student_id == student_id
    ).all()

    certifications = db.query(Certification).filter(
        Certification.student_id == student_id
    ).all()

    tasks = db.query(Task).filter(
        Task.student_id == student_id
    ).all()

    return {
        "student": {
            "student_id": student.student_id,
            "name": student.name,
            "email": student.email,
            "branch": student.branch,
            "semester": student.semester,
            "cgpa": student.cgpa,
            "career_goal": student.career_goal
        },
        "subjects": [
            {
                "subject_id": item.subject_id,
                "subject_name": item.subject_name,
                "marks": item.marks,
                "attendance": item.attendance
            }
            for item in subjects
        ],
        "skills": [
            {
                "skill_id": item.skill_id,
                "skill_name": item.skill_name,
                "skill_level": item.skill_level
            }
            for item in skills
        ],
        "projects": [
            {
                "project_id": item.project_id,
                "project_name": item.project_name,
                "technology": item.technology,
                "status": item.status,
                "description": item.description
            }
            for item in projects
        ],
        "certifications": [
            {
                "certification_id": item.certification_id,
                "certification_name": item.certification_name,
                "provider": item.provider,
                "status": item.status,
                "completion_date": item.completion_date
            }
            for item in certifications
        ],
        "tasks": [
            {
                "task_id": item.task_id,
                "task_name": item.task_name,
                "category": item.category,
                "deadline": item.deadline,
                "priority": item.priority,
                "status": item.status
            }
            for item in tasks
        ]
    }
# ============================================================
# UPDATE AND DELETE STUDENT RECORDS
# ============================================================

RECORD_CONFIG = {
    "subjects": {
        "model": Subject,
        "id_field": "subject_id",
        "allowed_fields": {"subject_name", "marks", "attendance"},
    },
    "skills": {
        "model": Skill,
        "id_field": "skill_id",
        "allowed_fields": {"skill_name", "skill_level"},
    },
    "projects": {
        "model": Project,
        "id_field": "project_id",
        "allowed_fields": {
            "project_name", "technology", "status", "description"
        },
    },
    "certifications": {
        "model": Certification,
        "id_field": "certification_id",
        "allowed_fields": {
            "certification_name", "provider", "status", "completion_date"
        },
    },
    "tasks": {
        "model": Task,
        "id_field": "task_id",
        "allowed_fields": {
            "task_name", "category", "deadline", "priority", "status"
        },
    },
}


def record_to_dict(record):
    """Convert a database record into a normal dictionary."""
    return {
        column.name: getattr(record, column.name)
        for column in record.__table__.columns
    }


# UPDATE RECORD
@app.put("/records/{record_type}/{record_id}")
def update_record(
    record_type: str,
    record_id: int,
    student_id: int,
    payload: dict,
    db: Session = Depends(get_db)
):
    config = RECORD_CONFIG.get(record_type)

    if not config:
        raise HTTPException(
            status_code=400,
            detail="Invalid record type"
        )

    model = config["model"]
    id_field = config["id_field"]
    allowed_fields = config["allowed_fields"]

    record = (
        db.query(model)
        .filter(
            getattr(model, id_field) == record_id,
            model.student_id == student_id
        )
        .first()
    )

    if not record:
        raise HTTPException(
            status_code=404,
            detail="Record not found for this student"
        )

    if not payload:
        raise HTTPException(
            status_code=400,
            detail="No update information provided"
        )

    invalid_fields = set(payload.keys()) - allowed_fields

    if invalid_fields:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid fields: {', '.join(sorted(invalid_fields))}"
        )

    for field, value in payload.items():
        setattr(record, field, value)

    try:
        db.commit()
        db.refresh(record)
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not update record"
        )

    return {
        "message": "Record updated successfully",
        "record": record_to_dict(record)
    }


# DELETE RECORD
@app.delete("/records/{record_type}/{record_id}")
def delete_record(
    record_type: str,
    record_id: int,
    student_id: int,
    db: Session = Depends(get_db)
):
    config = RECORD_CONFIG.get(record_type)

    if not config:
        raise HTTPException(
            status_code=400,
            detail="Invalid record type"
        )

    model = config["model"]
    id_field = config["id_field"]

    record = (
        db.query(model)
        .filter(
            getattr(model, id_field) == record_id,
            model.student_id == student_id
        )
        .first()
    )

    if not record:
        raise HTTPException(
            status_code=404,
            detail="Record not found for this student"
        )

    try:
        db.delete(record)
        db.commit()
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not delete record"
        )

    return {
        "message": "Record deleted successfully",
        "record_id": record_id
    }
@app.post("/ml/predict-academic-performance")
def predict_academic(
    data: AcademicPredictionInput
):
    try:
        input_data = data.model_dump()

        result = predict_academic_performance(input_data)

        return {
            "success": True,
            "prediction": result
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Prediction failed: {str(e)}"
        )
# SAVE ACADEMIC PREDICTION
@app.post("/ml/prediction-history/{student_id}")
def save_prediction_history(
    student_id: int,
    payload: dict,
    db: Session = Depends(get_db)
):
    student = db.query(Student).filter(
        Student.student_id == student_id
    ).first()

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    try:
        prediction = PredictionHistory(
            student_id=student_id,
            subject=payload.get("subject", "General"),
            predicted_score=float(payload["predicted_score"]),
            scale=payload.get("scale", "0-20"),
            model_name=payload.get(
                "model_name",
                "Random Forest Regressor"
            )
        )

        db.add(prediction)
        db.commit()
        db.refresh(prediction)

        return {
            "success": True,
            "message": "Prediction saved successfully",
            "prediction_id": prediction.prediction_id
        }

    except (KeyError, TypeError, ValueError):
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="A valid predicted_score is required"
        )


# GET STUDENT PREDICTION HISTORY
@app.get("/ml/prediction-history/{student_id}")
def get_prediction_history(
    student_id: int,
    db: Session = Depends(get_db)
):
    student = db.query(Student).filter(
        Student.student_id == student_id
    ).first()

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    predictions = (
        db.query(PredictionHistory)
        .filter(PredictionHistory.student_id == student_id)
        .order_by(PredictionHistory.prediction_id.desc())
        .all()
    )

    return {
        "success": True,
        "total": len(predictions),
        "history": [
            {
                "prediction_id": item.prediction_id,
                "subject": item.subject,
                "predicted_score": item.predicted_score,
                "scale": item.scale,
                "model_name": item.model_name,
                "created_at": (
                    item.created_at.isoformat()
                    if item.created_at else None
                )
            }
            for item in predictions
        ]
    }