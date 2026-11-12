
def analyze_academic_performance(subjects):

    weak_subjects = []
    attendance_risks = []
    strong_subjects = []

    total_marks = 0
    marks_count = 0

    for subject in subjects:

        # Check marks
        if subject.marks is not None:

            total_marks += subject.marks
            marks_count += 1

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

        # Check attendance
        if subject.attendance is not None:

            if subject.attendance < 75:
                attendance_risks.append({
                    "subject": subject.subject_name,
                    "attendance": subject.attendance
                })

    # Calculate average marks
    if marks_count > 0:
        average_marks = round(total_marks / marks_count, 2)
    else:
        average_marks = None

    # Generate recommendations
    recommendations = []

    for subject in weak_subjects:
        recommendations.append(
            f"Give additional study time to {subject['subject']}."
        )

    for subject in attendance_risks:
        recommendations.append(
            f"Improve attendance in {subject['subject']}."
        )

    if average_marks is not None and average_marks < 50:
        performance_status = "Needs Improvement"

    elif average_marks is not None and average_marks < 70:
        performance_status = "Average"

    elif average_marks is not None:
        performance_status = "Good"

    else:
        performance_status = "Insufficient Data"

    if not weak_subjects and not attendance_risks and marks_count > 0:
        recommendations.append(
            "Academic performance is currently satisfactory. Continue regular study and revision."
        )

    if marks_count == 0:
        recommendations.append(
            "Add subject marks to generate academic performance analysis."
        )

    return {
        "average_marks": average_marks,
        "performance_status": performance_status,
        "weak_subjects": weak_subjects,
        "strong_subjects": strong_subjects,
        "attendance_risks": attendance_risks,
        "recommendations": recommendations
    }
