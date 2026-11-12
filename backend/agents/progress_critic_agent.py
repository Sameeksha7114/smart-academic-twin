def analyze_progress(
    subjects,
    tasks,
    skills,
    projects,
    certifications
):
    # ---------------------------------
    # Academic Progress
    # ---------------------------------

    weak_subjects = []
    strong_subjects = []

    for subject in subjects:
        if subject.marks is not None:
            if subject.marks < 70:
                weak_subjects.append({
                    "subject": subject.subject_name,
                    "marks": subject.marks
                })
            elif subject.marks >= 80:
                strong_subjects.append({
                    "subject": subject.subject_name,
                    "marks": subject.marks
                })

    academic_progress = {
        "total_subjects": len(subjects),
        "weak_subjects": weak_subjects,
        "strong_subjects": strong_subjects
    }

    # ---------------------------------
    # Task Progress
    # ---------------------------------

    pending_tasks = []
    completed_tasks = []

    for task in tasks:
        status = (task.status or "").lower()

        if status == "completed":
            completed_tasks.append(task.task_name)
        else:
            pending_tasks.append({
                "task": task.task_name,
                "priority": task.priority,
                "deadline": task.deadline,
                "status": task.status
            })

    task_progress = {
        "total_tasks": len(tasks),
        "completed_tasks": len(completed_tasks),
        "pending_tasks": pending_tasks
    }

    # ---------------------------------
    # Skill Progress
    # ---------------------------------

    beginner_skills = []
    intermediate_skills = []
    advanced_skills = []

    for skill in skills:
        level = (skill.skill_level or "").lower()

        if level == "beginner":
            beginner_skills.append(skill.skill_name)

        elif level == "intermediate":
            intermediate_skills.append(skill.skill_name)

        elif level == "advanced":
            advanced_skills.append(skill.skill_name)

    skill_progress = {
        "total_skills": len(skills),
        "beginner": beginner_skills,
        "intermediate": intermediate_skills,
        "advanced": advanced_skills
    }

    # ---------------------------------
    # Project Progress
    # ---------------------------------

    completed_projects = []
    ongoing_projects = []
    other_projects = []

    for project in projects:
        status = (project.status or "").lower()

        if status == "completed":
            completed_projects.append(project.project_name)

        elif status in ["ongoing", "in progress"]:
            ongoing_projects.append(project.project_name)

        else:
            other_projects.append({
                "project": project.project_name,
                "status": project.status
            })

    project_progress = {
        "total_projects": len(projects),
        "completed_projects": completed_projects,
        "ongoing_projects": ongoing_projects,
        "other_projects": other_projects
    }

    # ---------------------------------
    # Certification Progress
    # ---------------------------------

    completed_certifications = []
    ongoing_certifications = []

    for certification in certifications:
        status = (certification.status or "").lower()

        if status == "completed":
            completed_certifications.append(
                certification.certification_name
            )
        else:
            ongoing_certifications.append({
                "certification": certification.certification_name,
                "status": certification.status
            })

    certification_progress = {
        "total_certifications": len(certifications),
        "completed_certifications": completed_certifications,
        "ongoing_certifications": ongoing_certifications
    }

    # ---------------------------------
    # Updated Recommendations
    # ---------------------------------

    recommendations = []

    if weak_subjects:
        for subject in weak_subjects:
            recommendations.append(
                f"Improve performance in {subject['subject']}."
            )

    if pending_tasks:
        recommendations.append(
            "Complete pending academic and career-related tasks."
        )

    if beginner_skills:
        recommendations.append(
            "Practice beginner-level skills and gradually move toward intermediate level."
        )

    if not projects:
        recommendations.append(
            "Start building a career-related project."
        )
    elif not completed_projects:
        recommendations.append(
            "Work toward completing at least one project."
        )

    if not certifications:
        recommendations.append(
            "Consider completing a relevant certification."
        )

    if not recommendations:
        recommendations.append(
            "Progress is currently on track. Continue improving academic and career skills."
        )

    # ---------------------------------
    # Overall Status
    # ---------------------------------

    issues = (
        len(weak_subjects)
        + len(pending_tasks)
        + len(beginner_skills)
    )

    if issues >= 3:
        overall_status = "Needs Improvement"

    elif issues > 0:
        overall_status = "Needs Attention"

    else:
        overall_status = "On Track"

    # ---------------------------------
    # Final Result
    # ---------------------------------

    return {
        "academic_progress": academic_progress,
        "task_progress": task_progress,
        "skill_progress": skill_progress,
        "project_progress": project_progress,
        "certification_progress": certification_progress,
        "overall_status": overall_status,
        "updated_recommendations": recommendations
    }