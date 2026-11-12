from datetime import date, datetime


# Read values from either a dictionary or a database object
def get_value(record, field, default=None):
    if isinstance(record, dict):
        return record.get(field, default)

    return getattr(record, field, default)


# Convert dates into text
def clean_deadline(value):
    if value is None:
        return None

    if isinstance(value, (date, datetime)):
        return value.isoformat()

    return str(value)


# Main Study Planner Agent
def create_study_plan(subjects, tasks):

    study_items = []

    # --------------------------------
    # 1. ANALYZE SUBJECT PERFORMANCE
    # --------------------------------

    for subject in subjects:

        subject_name = get_value(
            subject, "subject_name", "Unnamed Subject"
        )

        marks = get_value(subject, "marks")
        attendance = get_value(subject, "attendance")

        try:
            marks = float(marks) if marks is not None else None
        except (TypeError, ValueError):
            marks = None

        try:
            attendance = (
                float(attendance)
                if attendance is not None
                else None
            )
        except (TypeError, ValueError):
            attendance = None

        low_marks = marks is not None and marks < 70
        low_attendance = (
            attendance is not None and attendance < 75
        )

        # Skip subjects that do not need priority attention
        if not low_marks and not low_attendance:
            continue

        reasons = []

        if low_marks:
            reasons.append(
                f"Current marks are {marks:g}/100, "
                "below the 70-mark target"
            )

        if low_attendance:
            reasons.append(
                f"Attendance is {attendance:g}%, "
                "below the 75% target"
            )

        if marks is not None and marks < 50:
            priority = "High"
            duration = 60

            action = (
                "Revise the basic concepts, make short notes, "
                "and solve practice questions."
            )

        elif low_attendance or (
            marks is not None and marks < 70
        ):
            priority = "High" if low_attendance else "Medium"
            duration = 45

            action = (
                "Review the topics covered in class "
                "and complete a focused practice session."
            )

        else:
            priority = "Medium"
            duration = 30

            action = (
                "Revise the latest topics and solve "
                "a few practice questions."
            )

        study_items.append({
            "type": "Subject",
            "name": subject_name,
            "reason": ". ".join(reasons) + ".",
            "priority": priority,
            "duration_minutes": duration,
            "suggested_action": action,
            "marks": marks,
            "attendance": attendance
        })

    # --------------------------------
    # 2. ANALYZE PENDING TASKS
    # --------------------------------

    for task in tasks:

        task_name = get_value(
            task, "task_name", "Untitled Task"
        )

        task_status = str(
            get_value(task, "status", "Pending") or "Pending"
        ).strip()

        # Ignore completed tasks
        if task_status.lower() in {
            "completed", "complete", "done"
        }:
            continue

        task_priority = str(
            get_value(task, "priority", "Medium") or "Medium"
        ).strip().capitalize()

        if task_priority not in {"High", "Medium", "Low"}:
            task_priority = "Medium"

        deadline = clean_deadline(
            get_value(task, "deadline")
        )

        task_category = get_value(
            task, "category", "General"
        )

        if task_priority == "High":
            duration = 45
        elif task_priority == "Medium":
            duration = 30
        else:
            duration = 20

        reason = (
            f"This {task_category or 'general'} task "
            f"is still {task_status.lower()}."
        )

        if deadline:
            reason += f" Deadline: {deadline}."

        study_items.append({
            "type": "Task",
            "name": task_name,
            "reason": reason,
            "priority": task_priority,
            "duration_minutes": duration,
            "suggested_action": (
                "Work on this task and update its status "
                "after completion."
            ),
            "deadline": deadline,
            "status": task_status
        })

    # --------------------------------
    # 3. SORT BY PRIORITY
    # --------------------------------

    priority_order = {
        "High": 1,
        "Medium": 2,
        "Low": 3
    }

    study_items.sort(
        key=lambda item: priority_order.get(
            item.get("priority", "Medium"), 2
        )
    )

    # --------------------------------
    # 4. DEFAULT STUDY PLAN
    # --------------------------------

    if not study_items:

        study_items.append({
            "type": "General",
            "name": "Regular Revision",
            "reason": (
                "No weak subjects or pending tasks "
                "requiring priority attention were found."
            ),
            "priority": "Medium",
            "duration_minutes": 30,
            "suggested_action": (
                "Revise the latest topics from each subject "
                "and review your notes."
            )
        })

    # --------------------------------
    # 5. CALCULATE SUMMARY
    # --------------------------------

    total_study_minutes = sum(
        item.get("duration_minutes", 0)
        for item in study_items
    )

    high_priority_count = sum(
        1 for item in study_items
        if item.get("priority") == "High"
    )

    # --------------------------------
    # 6. RETURN RESULTS
    # --------------------------------

    return {
        "total_items": len(study_items),
        "total_study_minutes": total_study_minutes,
        "high_priority_items": high_priority_count,
        "study_plan": study_items
    }