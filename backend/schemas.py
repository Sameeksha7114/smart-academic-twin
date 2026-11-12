from pydantic import BaseModel, EmailStr, Field
from typing import Optional


# =========================
# STUDENT
# =========================

class StudentCreate(BaseModel):
    name: str
    email: EmailStr
    password: str
    branch: Optional[str] = None
    semester: Optional[int] = None
    cgpa: Optional[float] = None
    career_goal: Optional[str] = None


class StudentResponse(BaseModel):
    student_id: int
    name: str
    email: EmailStr
    branch: Optional[str] = None
    semester: Optional[int] = None
    cgpa: Optional[float] = None
    career_goal: Optional[str] = None

    class Config:
        from_attributes = True


# =========================
# LOGIN
# =========================

class LoginRequest(BaseModel):
    email: EmailStr
    password: str


# =========================
# SUBJECT
# =========================

class SubjectCreate(BaseModel):
    student_id: int
    subject_name: str
    marks: Optional[float] = None
    attendance: Optional[float] = None


class SubjectResponse(SubjectCreate):
    subject_id: int

    class Config:
        from_attributes = True


# =========================
# SKILL
# =========================

class SkillCreate(BaseModel):
    student_id: int
    skill_name: str
    skill_level: Optional[str] = None


class SkillResponse(SkillCreate):
    skill_id: int

    class Config:
        from_attributes = True


# =========================
# PROJECT
# =========================

class ProjectCreate(BaseModel):
    student_id: int
    project_name: str
    technology: Optional[str] = None
    status: Optional[str] = None
    description: Optional[str] = None


class ProjectResponse(ProjectCreate):
    project_id: int

    class Config:
        from_attributes = True


# =========================
# CERTIFICATION
# =========================

class CertificationCreate(BaseModel):
    student_id: int
    certification_name: str
    provider: Optional[str] = None
    status: Optional[str] = None
    completion_date: Optional[str] = None


class CertificationResponse(CertificationCreate):
    certification_id: int

    class Config:
        from_attributes = True


# =========================
# TASK
# =========================

class TaskCreate(BaseModel):
    student_id: int
    task_name: str
    category: Optional[str] = None
    deadline: Optional[str] = None
    priority: Optional[str] = None
    status: Optional[str] = None


class TaskResponse(TaskCreate):
    task_id: int

    class Config:
        from_attributes = True

# =========================
# STUDENT PROFILE UPDATE
# =========================

class StudentUpdate(BaseModel):
    name: Optional[str] = None
    branch: Optional[str] = None
    semester: Optional[int] = Field(default=None, ge=1, le=12)
    cgpa: Optional[float] = Field(default=None, ge=0, le=10)
    career_goal: Optional[str] = None
from pydantic import BaseModel, Field
from typing import Optional


class AcademicPredictionInput(BaseModel):
    school: str = "GP"
    sex: str = "F"
    age: int = Field(default=18, ge=15, le=25)
    address: str = "U"
    famsize: str = "GT3"
    Pstatus: str = "T"

    Medu: int = Field(default=3, ge=0, le=4)
    Fedu: int = Field(default=3, ge=0, le=4)

    Mjob: str = "other"
    Fjob: str = "other"
    reason: str = "course"
    guardian: str = "mother"

    traveltime: int = 1
    studytime: int = 2
    failures: int = 0

    schoolsup: str = "no"
    famsup: str = "yes"
    paid: str = "no"
    activities: str = "yes"
    nursery: str = "yes"
    higher: str = "yes"
    internet: str = "yes"
    romantic: str = "no"

    famrel: int = 4
    freetime: int = 3
    goout: int = 3
    Dalc: int = 1
    Walc: int = 2
    health: int = 4
    absences: int = 2

    subject: str = "Mathematics"   