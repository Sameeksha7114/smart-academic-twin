def orchestrate_agents(
    academic_result,
    career_result,
    study_plan_result,
    project_result,
    opportunity_result,
    progress_result
):
    return {
        "academic": academic_result,
        "career": career_result,
        "study_plan": study_plan_result,
        "projects": project_result,
        "opportunities": opportunity_result,
        "progress": progress_result
    }