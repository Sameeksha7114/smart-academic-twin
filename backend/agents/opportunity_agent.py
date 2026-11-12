def find_opportunities(student, skills, projects):
    career = student.career_goal or "General"

    opportunities = []

    if career == "AI/ML Engineer":
        opportunities = [
            {
                "title": "AI/ML Internship",
                "type": "Internship",
                "focus": "Machine Learning and Artificial Intelligence",
                "reason": "Relevant to your AI/ML Engineer career goal."
            },
            {
                "title": "Machine Learning Hackathon",
                "type": "Hackathon",
                "focus": "Machine Learning",
                "reason": "Provides practical ML problem-solving experience."
            },
            {
                "title": "AI Project Competition",
                "type": "Competition",
                "focus": "Artificial Intelligence",
                "reason": "Helps demonstrate AI project skills."
            },
            {
                "title": "Deep Learning Course",
                "type": "Course",
                "focus": "Deep Learning",
                "reason": "Helps develop an important skill for AI/ML roles."
            }
        ]

    elif career == "Data Scientist":
        opportunities = [
            {
                "title": "Data Science Internship",
                "type": "Internship",
                "focus": "Data Analysis and Machine Learning",
                "reason": "Relevant to your Data Scientist career goal."
            },
            {
                "title": "Data Analytics Hackathon",
                "type": "Hackathon",
                "focus": "Data Analytics",
                "reason": "Provides practical data analysis experience."
            },
            {
                "title": "Data Science Competition",
                "type": "Competition",
                "focus": "Machine Learning",
                "reason": "Helps build a practical data science portfolio."
            }
        ]

    elif career == "Software Engineer":
        opportunities = [
            {
                "title": "Software Development Internship",
                "type": "Internship",
                "focus": "Software Development",
                "reason": "Relevant to your Software Engineer career goal."
            },
            {
                "title": "Coding Hackathon",
                "type": "Hackathon",
                "focus": "Programming",
                "reason": "Provides practical software development experience."
            },
            {
                "title": "Full Stack Development Course",
                "type": "Course",
                "focus": "Web Development",
                "reason": "Helps develop modern software development skills."
            }
        ]

    else:
        opportunities = [
            {
                "title": "Technical Internship",
                "type": "Internship",
                "focus": "Technology",
                "reason": "Provides practical industry experience."
            },
            {
                "title": "Technical Hackathon",
                "type": "Hackathon",
                "focus": "Technology",
                "reason": "Provides practical problem-solving experience."
            }
        ]

    return {
        "target_career": career,
        "total_opportunities": len(opportunities),
        "opportunities": opportunities
    }