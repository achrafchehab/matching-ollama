from db.queries import get_job, get_applications
from db.connection import conn

from utils.cv_loader import load_cv

from ai.preprocess import preprocess_text
from ai.embedding_model import get_embedding
from ai.scorer import calculate_similarity


def main():

    job_id = 4002


    job = get_job(job_id)

    if job is None:
        print("Job not found")
        return


    job_skills = preprocess_text(job.Skills)


    job_skills_list = [
        skill.strip()
        for skill in job_skills.split(",")
        if skill.strip()
    ]

    job_embedding = get_embedding(job_skills)


    applications = get_applications(job_id)

    results = []

    cursor = conn.cursor()

    for app in applications:

        application_id = app.ApplicationID
        candidate_id = app.CandidateId
        job_posting_id = app.JobPostingID

        print(f"\nMatching Candidate {candidate_id}...")


        cv_file_name = app.CvPath


        cv_file_name = cv_file_name.replace(".pdf", "")

        cv_text = load_cv(cv_file_name)

        if cv_text == "":
            continue


        cv_text = preprocess_text(cv_text)


        found_skills = []

        for skill in job_skills_list:
            if skill in cv_text:
                found_skills.append(skill)


        found_skills_text = ", ".join(found_skills)


        cv_embedding = get_embedding(cv_text)


        score = calculate_similarity(
            job_embedding,
            cv_embedding
        )


        results.append({
            "candidate_id": candidate_id,
            "score": score,
            "found_skills": found_skills
        })



        cursor.execute("""
            SELECT Id
            FROM MatchCV
            WHERE ApplicationID = ?
        """, (application_id,))

        existing_match = cursor.fetchone()


        if existing_match:

            cursor.execute("""
                UPDATE MatchCV
                SET
                    JobPostingID = ?,
                    CandidateId = ?,
                    Skills = ?,
                    Matching_Score = ?
                WHERE ApplicationID = ?
            """,
            (
                job_posting_id,
                candidate_id,
                found_skills_text,
                score,
                application_id
            ))

            print("MatchCV Updated")


        else:

            cursor.execute("""
                INSERT INTO MatchCV
                (
                    ApplicationID,
                    JobPostingID,
                    CandidateId,
                    Skills,
                    Matching_Score
                )
                VALUES (?, ?, ?, ?, ?)
            """,
            (
                application_id,
                job_posting_id,
                candidate_id,
                found_skills_text,
                score
            ))

            print("MatchCV Inserted")

        conn.commit()


    results = sorted(
        results,
        key=lambda x: x["score"],
        reverse=True
    )

    print("\n=========== FINAL RANKING ===========\n")

    for r in results:

        print(f"Candidate ID : {r['candidate_id']}")
        print(f"Matching Score : {r['score']} %")

        print("Skills Found In CV :")

        if len(r["found_skills"]) == 0:
            print("No skills found")
        else:
            for skill in r["found_skills"]:
                print(f"- {skill}")

        print("\n----------------------------------\n")


if __name__ == "__main__":
    main()