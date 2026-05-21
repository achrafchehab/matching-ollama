from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from db.queries import get_job, get_applications
from db.connection import conn

from utils.cv_loader import load_cv
from ai.preprocess import preprocess_text
from ai.embedding_model import get_embedding
from ai.scorer import calculate_similarity
from ai.llama_analyzer import analyze_with_llama


app = FastAPI(title="CV Matching API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def home():
    return {"message": "API Running"}


@app.get("/match/{job_id}")
def match(job_id: int):

    job = get_job(job_id)

    if not job:
        return {"error": "Job not found"}

    job_skills = preprocess_text(job.Skills)

    job_embedding = get_embedding(job_skills)

    applications = get_applications(job_id)

    cursor = conn.cursor()

    results = []

    for app_data in applications:

        application_id = app_data.ApplicationID
        candidate_id = app_data.CandidateId
        job_posting_id = app_data.JobPostingID

        cv_text = load_cv(app_data.CvPath.replace(".pdf", ""))

        if not cv_text:
            continue

        cv_text = preprocess_text(cv_text)

        cv_embedding = get_embedding(cv_text)

        score = calculate_similarity(job_embedding, cv_embedding)


        llama_result = analyze_with_llama(job.Skills, cv_text)


        job_skills_list = job_skills.split(",")
        found_skills = [
            s.strip()
            for s in job_skills_list
            if s.strip() in cv_text
        ]

        found_skills_text = ", ".join(found_skills)


        cursor.execute("""
            SELECT Id FROM MatchCV WHERE ApplicationID = ?
        """, (application_id,))

        exists = cursor.fetchone()

        if exists:

            cursor.execute("""
                UPDATE MatchCV
                SET JobPostingID=?,
                    CandidateId=?,
                    Skills=?,
                    Matching_Score=?
                WHERE ApplicationID=?
            """, (
                job_posting_id,
                candidate_id,
                found_skills_text,
                score,
                application_id
            ))

        else:

            cursor.execute("""
                INSERT INTO MatchCV
                (ApplicationID, JobPostingID, CandidateId, Skills, Matching_Score)
                VALUES (?, ?, ?, ?, ?)
            """, (
                application_id,
                job_posting_id,
                candidate_id,
                found_skills_text,
                score
            ))

        conn.commit()

        results.append({
            "candidate_id": candidate_id,
            "score": score,
            "skills": found_skills,
            "llama_analysis": llama_result
        })

    results = sorted(results, key=lambda x: x["score"], reverse=True)

    return {
        "job_id": job_id,
        "results": results
    }