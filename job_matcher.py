import pandas as pd

df = pd.read_csv("resume_data.csv")

def find_best_match(resume_text):

    resume_text = resume_text.lower()

    best_score = 0

    best_job = ""

    found_skills = []

    required_skills = []

    for _, row in df.iterrows():

        req = str(row["skills_required"])

        req_lower = req.lower()

        skills = []

        for skill in req_lower.split():

            if skill in resume_text:

                skills.append(skill)

        score = len(skills)

        if score > best_score:

            best_score = score

            best_job = row["\ufeffjob_position_name"]

            found_skills = skills

            required_skills = req.split()

    return best_job, found_skills, required_skills