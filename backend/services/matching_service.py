from backend.embeddings.embedding_model import embedding_model
from backend.vector_db.chroma_store import chroma_store
from backend.services.skill_analyzer import (
    extract_job_skills,
    compare_skills,
    generate_recommendation
)
from backend.services.llm_explainer import generate_candidate_explanation
from backend.database.models import JobDescription, MatchResult
from backend.database.connection import SessionLocal


def calculate_match_score(distance):
    score = (1 - distance) * 100
    score = max(0, min(score, 100))
    return round(score, 2)


def match_job_description(job_description, top_k=5):

    db = SessionLocal()

    try:
        job_embedding = embedding_model.generate_embedding(
            job_description
        )

        results = chroma_store.search(
            job_embedding,
            results=top_k
        )

        ids = results["ids"][0]
        metadata = results["metadatas"][0]
        distances = results["distances"][0]

        job_skills = extract_job_skills(
            job_description
        )

        # Save job description
        job = JobDescription(
            description=job_description
        )

        db.add(job)
        db.commit()
        db.refresh(job)

        candidates = []

        for i in range(len(ids)):

            candidate_name = metadata[i].get(
                "name"
            )

            candidate_skills = metadata[i].get(
                "skills",
                ""
            )

            skill_analysis = compare_skills(
                candidate_skills,
                job_skills
            )

            match_score = calculate_match_score(
                distances[i]
            )

            matched_skills = skill_analysis[
                "matched_skills"
            ]

            missing_skills = skill_analysis[
                "missing_skills"
            ]

            ai_analysis = generate_candidate_explanation(
                candidate_name,
                match_score,
                matched_skills,
                missing_skills
            )

            candidate_id = metadata[i].get(
                "candidate_id"
            )

            # Store match result only if candidate exists in PostgreSQL
            if candidate_id:

                match = MatchResult(
                    candidate_id=candidate_id,
                    job_id=job.id,
                    score=match_score,
                    ai_analysis=ai_analysis
                )

                db.add(match)

            candidate = {
                "resume_id": ids[i],
                "name": candidate_name,
                "skills": candidate_skills,
                "match_score": match_score,
                "matched_skills": matched_skills,
                "missing_skills": missing_skills,
                "recommendation": generate_recommendation(
                    missing_skills
                ),
                "ai_analysis": ai_analysis
            }

            candidates.append(candidate)

        db.commit()

        candidates = sorted(
            candidates,
            key=lambda x: x["match_score"],
            reverse=True
        )

        return candidates

    finally:
        db.close()