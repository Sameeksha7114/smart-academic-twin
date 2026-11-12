from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.sql import func

from database import Base


class Student(Base):
    __tablename__ = "students"

    student_id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(150), unique=True, nullable=False)
    branch = Column(String(100))
    semester = Column(Integer)
    cgpa = Column(Float)
    career_goal = Column(String(200))
    password_hash = Column(String(255))
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class Subject(Base):
    __tablename__ = "subjects"

    subject_id = Column(Integer, primary_key=True, index=True)
    student_id = Column(
        Integer,
        ForeignKey("students.student_id"),
        nullable=False
    )
    subject_name = Column(String(100), nullable=False)
    marks = Column(Float)
    attendance = Column(Float)


class Skill(Base):
    __tablename__ = "skills"

    skill_id = Column(Integer, primary_key=True, index=True)
    student_id = Column(
        Integer,
        ForeignKey("students.student_id"),
        nullable=False
    )
    skill_name = Column(String(100), nullable=False)
    skill_level = Column(String(50))


class Project(Base):
    __tablename__ = "projects"

    project_id = Column(Integer, primary_key=True, index=True)
    student_id = Column(
        Integer,
        ForeignKey("students.student_id"),
        nullable=False
    )
    project_name = Column(String(200), nullable=False)
    technology = Column(String(300))
    status = Column(String(50))
    description = Column(String(1000))


class Certification(Base):
    __tablename__ = "certifications"

    certification_id = Column(Integer, primary_key=True, index=True)
    student_id = Column(
        Integer,
        ForeignKey("students.student_id"),
        nullable=False
    )
    certification_name = Column(String(200), nullable=False)
    provider = Column(String(100))
    status = Column(String(50))
    completion_date = Column(String(50))


class Task(Base):
    __tablename__ = "tasks"

    task_id = Column(Integer, primary_key=True, index=True)
    student_id = Column(
        Integer,
        ForeignKey("students.student_id"),
        nullable=False
    )
    task_name = Column(String(200), nullable=False)
    category = Column(String(100))
    deadline = Column(String(50))
    priority = Column(String(30))
    status = Column(String(50))
class PredictionHistory(Base):
    __tablename__ = "prediction_history"

    prediction_id = Column(Integer, primary_key=True, index=True)
    student_id = Column(
        Integer,
        ForeignKey("students.student_id"),
        nullable=False
    )
    subject = Column(String(100))
    predicted_score = Column(Float, nullable=False)
    scale = Column(String(20), default="0-20")
    model_name = Column(String(100))
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )