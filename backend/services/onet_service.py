from pathlib import Path
import pandas as pd


# Locate the backend folder and O*NET datasets
BASE_DIR = Path(__file__).resolve().parent.parent
DATASET_DIR = BASE_DIR / "datasets"

OCCUPATION_FILE = DATASET_DIR / "occupation_data.csv"
SKILLS_FILE = DATASET_DIR / "essential_skills.csv"


# Related occupation titles for common career goals
CAREER_ALIASES = {
    "ai/ml engineer": [
        "Data Scientists",
        "Computer and Information Research Scientists",
        "Software Developers",
    ],
    "machine learning engineer": [
        "Data Scientists",
        "Computer and Information Research Scientists",
        "Software Developers",
    ],
    "data scientist": [
        "Data Scientists",
        "Statisticians",
        "Operations Research Analysts",
    ],
    "data analyst": [
        "Data Scientists",
        "Business Intelligence Analysts",
        "Operations Research Analysts",
    ],
    "software engineer": [
        "Software Developers",
        "Computer Programmers",
        "Software Quality Assurance Analysts and Testers",
    ],
}


def load_onet_data():
    """Load occupation and essential-skill datasets."""

    if not OCCUPATION_FILE.exists():
        raise FileNotFoundError(
            f"Occupation dataset not found: {OCCUPATION_FILE}"
        )

    if not SKILLS_FILE.exists():
        raise FileNotFoundError(
            f"Essential skills dataset not found: {SKILLS_FILE}"
        )

    occupations = pd.read_csv(OCCUPATION_FILE)
    skills = pd.read_csv(SKILLS_FILE)

    required_occupation_columns = {
        "O*NET-SOC Code",
        "Title",
        "Description",
    }

    required_skill_columns = {
        "O*NET-SOC Code",
        "Title",
        "Element Name",
        "Scale ID",
        "Data Value",
    }

    if not required_occupation_columns.issubset(occupations.columns):
        raise ValueError("Occupation dataset is missing required columns.")

    if not required_skill_columns.issubset(skills.columns):
        raise ValueError("Essential skills dataset is missing required columns.")

    skills["Data Value"] = pd.to_numeric(
        skills["Data Value"], errors="coerce"
    )

    return occupations, skills


def get_career_aliases(career_goal):
    """Find occupation titles related to the student's career goal."""

    goal = career_goal.strip().lower()

    for key, aliases in CAREER_ALIASES.items():
        if key in goal or goal in key:
            return aliases

    # General fallback: search using the student's career-goal words.
    ignored_words = {
        "engineer", "engineering", "developer",
        "professional", "career", "the", "and",
    }

    keywords = [
        word for word in goal.replace("/", " ").replace("-", " ").split()
        if word not in ignored_words
    ]

    return keywords


def search_occupations(career_goal, limit=5):
    """Find occupations that match a career goal."""

    occupations, _ = load_onet_data()
    aliases = get_career_aliases(career_goal)

    matches = []

    for _, occupation in occupations.iterrows():
        title = str(occupation["Title"])
        description = str(occupation["Description"])

        score = 0

        for alias in aliases:
            alias_lower = alias.lower()

            if alias_lower == title.lower():
                score += 10
            elif alias_lower in title.lower():
                score += 7
            elif alias_lower in description.lower():
                score += 2

        if score > 0:
            matches.append({
                "occupation_code": occupation["O*NET-SOC Code"],
                "title": title,
                "description": description,
                "match_score": score,
            })

    matches.sort(
        key=lambda item: (-item["match_score"], item["title"])
    )

    return matches[:limit]


def get_occupation_skills(occupation_code, limit=12):
    """Return the most important skills for one occupation."""

    _, skills = load_onet_data()

    occupation_skills = skills[
        (skills["O*NET-SOC Code"] == occupation_code)
        & (skills["Scale ID"] == "IM")
    ].copy()

    occupation_skills = occupation_skills.dropna(
        subset=["Element Name", "Data Value"]
    )

    occupation_skills = occupation_skills.sort_values(
        by="Data Value",
        ascending=False,
    )

    result = []

    for _, skill in occupation_skills.head(limit).iterrows():
        result.append({
            "skill_name": str(skill["Element Name"]),
            "importance": round(float(skill["Data Value"]), 2),
        })

    return result


def get_career_recommendations(career_goal, limit=5):
    """Find matching careers and their important workplace skills."""

    occupations = search_occupations(career_goal, limit=limit)

    recommendations = []

    for occupation in occupations:
        recommendations.append({
            "occupation_code": occupation["occupation_code"],
            "occupation": occupation["title"],
            "description": occupation["description"],
            "match_score": occupation["match_score"],
            "important_skills": get_occupation_skills(
                occupation["occupation_code"]
            ),
        })

    return recommendations


if __name__ == "__main__":
    goal = "AI/ML Engineer"

    print("\nCAREER GOAL:", goal)
    print("=" * 60)

    recommendations = get_career_recommendations(goal)

    if not recommendations:
        print("No matching occupations found.")
    else:
        for index, career in enumerate(recommendations, start=1):
            print(f"\n{index}. {career['occupation']}")
            print("Occupation code:", career["occupation_code"])
            print("Match score:", career["match_score"])
            print("Important workplace skills:")

            for skill in career["important_skills"]:
                print(
                    f"  - {skill['skill_name']}: "
                    f"{skill['importance']}"
                )
                