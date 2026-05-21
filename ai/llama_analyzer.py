import requests
from config import OLLAMA_HOST, MODEL_NAME


def analyze_with_llama(job_description, cv_text):

    prompt = f"""
You are a recruitment AI expert.

Analyze the CV vs Job Description.

Return:
- Matching skills
- Missing skills
- Recommendation (Hire / Maybe / Reject)
- Short explanation

JOB:
{job_description}

CV:
{cv_text}
"""

    response = requests.post(
        f"{OLLAMA_HOST}/api/generate",
        json={
            "model": MODEL_NAME,
            "prompt": prompt,
            "stream": False
        }
    )

    return response.json()["response"]