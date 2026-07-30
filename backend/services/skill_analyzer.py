# backend/services/skill_analyzer.py

from backend.utils.logger import logger

SKILL_DATABASE = [

    # Programming
    "python",
    "java",
    "javascript",
    "typescript",
    "c++",

    # ML / AI
    "machine learning",
    "deep learning",
    "tensorflow",
    "pytorch",
    "scikit-learn",
    "computer vision",
    "nlp",

    # Backend
    "fastapi",
    "django",
    "flask",
    "rest api",

    # Database
    "sql",
    "postgresql",
    "mongodb",

    # DevOps
    "docker",
    "kubernetes",
    "aws",
    "azure",
    "git",
    "linux",

    # Data
    "pandas",
    "numpy",
    "mlflow"

]

def extract_job_skills(job_description):
    """
    Extract required skills from job description.
    """
    text = job_description.lower()
    skills = []

    for skill in SKILL_DATABASE:

        if skill in text:
            skills.append(skill)

    return skills

def compare_skills(
        candidate_skills,
        required_skills
):
    """
    Compare candidate skills with job requirements.
    """

    candidate_skills = [
        skill.strip().lower()
        for skill in candidate_skills.split(",")
    ]

    matched = []
    missing = []

    for skill in required_skills:
        if skill in candidate_skills:
            matched.append(skill)
        else:
            missing.append(skill)

    return {
        "matched_skills": matched,
        "missing_skills": missing
    }

def generate_recommendation(
        missing_skills
):
    if not missing_skills:
        return (
            "Excellent match. "
            "Candidate already covers the required skills."
        )

    skills = ", ".join(
        missing_skills
    )

    return (
        f"Improve job readiness by learning: {skills}."
    )