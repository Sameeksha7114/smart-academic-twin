def generate_daily_decisions(
    academic_result,
    career_result,
    study_plan_result,
    project_result,
    opportunity_result,
    progress_result
):
    actions = []

    # ---------------------------------
    # 1. Academic priorities
    # ---------------------------------

    weak_subjects = academic_result.get(
        "weak_subjects", []
    )

    for subject in weak_subjects:
        actions.append({
            "action": f"Study {subject['subject']}",
            "reason": f"Low marks: {subject['marks']}",
            "category": "Academic",
            "priority": "High"
        })

    # ---------------------------------
    # 2. Pending high-priority tasks
    # ---------------------------------

    study_items = study_plan_result.get(
        "study_plan", []
    )

    for item in study_items:
        if item.get("priority") == "High":
            actions.append({
                "action": item["name"],
                "reason": item["reason"],
                "category": item.get("type", "Study"),
                "priority": "High"
            })

    # ---------------------------------
    # 3. Career skill gaps
    # ---------------------------------

    missing_skills = career_result.get(
        "missing_skills", []
    )

    for skill in missing_skills[:2]:
        actions.append({
            "action": f"Learn {skill}",
            "reason": "Skill gap identified for target career",
            "category": "Career",
            "priority": "Medium"
        })

    # ---------------------------------
    # 4. Project recommendation
    # ---------------------------------

    recommended_projects = project_result.get(
        "recommended_projects", []
    )

    if recommended_projects:
        project = recommended_projects[0]

        actions.append({
            "action": f"Start project: {project['project_name']}",
            "reason": project["reason"],
            "category": "Project",
            "priority": "Medium"
        })

    # ---------------------------------
    # 5. Opportunity
    # ---------------------------------

    opportunities = opportunity_result.get(
        "opportunities", []
    )

    if opportunities:
        opportunity = opportunities[0]

        actions.append({
            "action": f"Explore {opportunity['title']}",
            "reason": opportunity["reason"],
            "category": "Opportunity",
            "priority": "Low"
        })

    # ---------------------------------
    # 6. Sort by priority
    # ---------------------------------

    priority_order = {
        "High": 1,
        "Medium": 2,
        "Low": 3
    }

    actions.sort(
        key=lambda action: priority_order.get(
            action["priority"],
            4
        )
    )

    # ---------------------------------
    # 7. Limit daily actions
    # ---------------------------------

    actions = actions[:5]

    # ---------------------------------
    # 8. Default action
    # ---------------------------------

    if not actions:
        actions.append({
            "action": "Regular Revision",
            "reason": "No urgent actions identified",
            "category": "General",
            "priority": "Medium"
        })

    return {
        "total_actions": len(actions),
        "actions": actions
    }