import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

def generate_candidate_explanation(
    candidate_name,
    match_score,
    matched_skills,
    missing_skills
):
    prompt = f"""
    You are an expert technical recruiter.

    Analyze this candidate for the given job match.

    Return the report exactly in this format:

    Candidate Summary:
    Write 2-3 sentences.

    Strengths:
    - skill 1
    - skill 2
    - skill 3

    Missing Skills:
    - skill 1
    - skill 2

    Recruiter Recommendation:
    Write a short recommendation.

    Candidate:
    {candidate_name}

    Match Score:
    {match_score}%

    Matched Skills:
    {matched_skills}

    Missing Skills:
    {missing_skills}
    """

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.3
    )

    return response.choices[0].message.content