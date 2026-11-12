
from services.onet_service import get_career_recommendations


# Technical skills expected for different career paths
REQUIRED_TECHNICAL_SKILLS = {
    "AI/ML Engineer": [
        "Python",
        "Machine Learning",
        "Deep Learning",
        "SQL",
        "Data Structures"
    ],
    "Data Scientist": [
        "Python",
        "Statistics",
        "Machine Learning",
        "SQL",
        "Data Visualization"
    ],
    "Software Engineer": [
        "Python",
        "Data Structures",
        "Algorithms",
        "SQL",
        "Git"
    ]
}


def normalize_skill(skill_name):
    """Normalize skill names for case-insensitive comparison."""
    return " ".join(str(skill_name).strip().lower().split())


def get_required_technical_skills(target_career):
    """Find technical skills for the selected career."""

    target = normalize_skill(target_career)

    for career, required_skills in REQUIRED_TECHNICAL_SKILLS.items():
        if normalize_skill(career) == target:
            return required_skills

    # Support common variations of career titles
    if "ai" in target or "machine learning" in target:
        return REQUIRED_TECHNICAL_SKILLS["AI/ML Engineer"]

    if "data scientist" in target:
        return REQUIRED_TECHNICAL_SKILLS["Data Scientist"]

    if "software" in target:
        return REQUIRED_TECHNICAL_SKILLS["Software Engineer"]

    return []


def analyze_career_profile(student, skills, projects, certifications):

    target_career = student.career_goal or "Not specified"

    # ------------------------------------------
    # 1. Analyze the student's technical skills
    # ------------------------------------------

    expected_skills = get_required_technical_skills(
        target_career
    )

    student_skills = [
        skill.skill_name for skill in skills
    ]

    student_skill_names = {
        normalize_skill(skill)
        for skill in student_skills
    }

    missing_technical_skills = []

    for required_skill in expected_skills:
        if normalize_skill(required_skill) not in student_skill_names:
            missing_technical_skills.append(required_skill)

    # ------------------------------------------
    # 2. Retrieve career information from O*NET
    # ------------------------------------------

    career_matches = []
    workplace_skills = []
    missing_workplace_skills = []
    onet_error = None

    try:
        career_matches = get_career_recommendations(
            target_career,
            limit=5
        )

        # Combine important skills from matching occupations.
        # Keep the highest importance score for duplicate skills.
        combined_skills = {}

        for career in career_matches:
            for skill in career.get("important_skills", []):

                skill_name = skill["skill_name"]
                normalized_name = normalize_skill(skill_name)

                importance = float(skill["importance"])

                if (
                    normalized_name not in combined_skills
                    or importance > combined_skills[normalized_name]["importance"]
                ):
                    combined_skills[normalized_name] = {
                        "skill_name": skill_name,
                        "importance": importance
                    }

        # Sort skills by importance.
        workplace_skills = sorted(
            combined_skills.values(),
            key=lambda item: item["importance"],
            reverse=True
        )

        # Compare O*NET skills with student skills.
        for skill in workplace_skills:

            normalized_name = normalize_skill(
                skill["skill_name"]
            )

            if normalized_name not in student_skill_names:
                missing_workplace_skills.append(skill)

    except Exception as error:
        # Keep the existing technical recommendations working
        # even if the O*NET dataset is unavailable.
        onet_error = str(error)

    # ------------------------------------------
    # 3. Generate recommendations
    # ------------------------------------------

    recommendations = []

    # Technical skill recommendations
    for skill in missing_technical_skills:
        recommendations.append(
            f"Learn and practice {skill}."
        )

    # Workplace skill recommendations
    for skill in missing_workplace_skills[:5]:
        recommendations.append(
            f"Improve {skill['skill_name']} "
            f"(O*NET importance: {skill['importance']})."
        )

    # Project recommendations
    if not projects:
        recommendations.append(
            "Build at least one project related to your target career."
        )

    # Certification recommendations
    if not certifications:
        recommendations.append(
            "Consider completing a relevant certification."
        )

    if not recommendations:
        recommendations.append(
            "Continue improving your skills and building career-related projects."
        )

    # ------------------------------------------
    # 4. Return complete career analysis
    # ------------------------------------------

    return {
        "target_career": target_career,

        "current_skills": student_skills,

        # Existing field retained
        "missing_skills": missing_technical_skills,

        "missing_technical_skills": missing_technical_skills,

        "career_matches": career_matches,

        "workplace_skills": workplace_skills,

        "missing_workplace_skills": missing_workplace_skills,

        "projects_count": len(projects),

        "certifications_count": len(certifications),

        "recommendations": recommendations,

        "onet_available": onet_error is None,

        "onet_error": onet_error
    }
