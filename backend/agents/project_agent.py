def recommend_projects(student, skills, projects):
    career = student.career_goal or "General"

    recommendations = []

    if career == "AI/ML Engineer":
        recommendations = [
            {
                "project_name": "Student Performance Prediction",
                "technologies": "Python, Pandas, Scikit-learn",
                "reason": "Builds practical machine learning skills."
            },
            {
                "project_name": "AI Recommendation System",
                "technologies": "Python, Machine Learning",
                "reason": "Develops recommendation and personalization skills."
            },
            {
                "project_name": "RAG-based Academic Assistant",
                "technologies": "Python, FastAPI, Vector Database, LLM",
                "reason": "Develops modern AI application development skills."
            }
        ]

    elif career == "Data Scientist":
        recommendations = [
            {
                "project_name": "Student Performance Analysis",
                "technologies": "Python, Pandas, Matplotlib",
                "reason": "Builds data analysis and visualization skills."
            },
            {
                "project_name": "Customer Churn Prediction",
                "technologies": "Python, Pandas, Scikit-learn",
                "reason": "Provides practical classification experience."
            }
        ]

    elif career == "Software Engineer":
        recommendations = [
            {
                "project_name": "Task Management Application",
                "technologies": "Python, FastAPI, SQLite",
                "reason": "Builds backend development skills."
            },
            {
                "project_name": "Full Stack Student Portal",
                "technologies": "React, FastAPI, SQLite",
                "reason": "Provides full-stack development experience."
            }
        ]

    else:
        recommendations = [
            {
                "project_name": "Personal Portfolio Application",
                "technologies": "HTML, CSS, JavaScript",
                "reason": "Creates a practical project for demonstrating skills."
            }
        ]

    # Remove projects that the student already has
    existing_project_names = [
        project.project_name.lower()
        for project in projects
    ]

    filtered_recommendations = []

    for project in recommendations:
        if project["project_name"].lower() not in existing_project_names:
            filtered_recommendations.append(project)

    return {
        "target_career": career,
        "existing_projects": [
            project.project_name for project in projects
        ],
        "recommended_projects": filtered_recommendations
    }