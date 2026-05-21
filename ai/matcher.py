from ai.preprocess import preprocess_text
from ai.embedding_model import get_embedding
from ai.scorer import calculate_similarity
from ai.llama_analyzer import analyze_matching

from utils.cv_loader import load_cv

def match_cv_with_job(job_description, candidate_id):

    cv_text = load_cv(candidate_id)

    if cv_text == "":
        return {
            "candidate_id": candidate_id,
            "score": 0,
            "analysis": "CV not found"
        }


    job_description = preprocess_text(job_description)
    cv_text = preprocess_text(cv_text)


    job_embedding = get_embedding(job_description)
    cv_embedding = get_embedding(cv_text)


    score = calculate_similarity(
        job_embedding,
        cv_embedding
    )


    analysis = analyze_matching(
        job_description,
        cv_text
    )

    return {
        "candidate_id": candidate_id,
        "score": score,
        "analysis": analysis
    }