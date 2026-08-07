from django.core.mail import send_mail
from django.conf import settings
import random
import pandas as pd
from difflib import SequenceMatcher
import os

# -------------------------------
# Load and normalize dataset
# -------------------------------
CSV_PATH = os.path.join(os.path.dirname(__file__), "naukri.csv")
JOBS_DF = pd.read_csv(CSV_PATH)

# Normalize column names (strip spaces and lowercase)
JOBS_DF.columns = [c.strip().lower() for c in JOBS_DF.columns]

# Rename expected columns
if "job title" in JOBS_DF.columns:
    JOBS_DF.rename(columns={"job title": "job_title"}, inplace=True)
elif "title" in JOBS_DF.columns:
    JOBS_DF.rename(columns={"title": "job_title"}, inplace=True)

if "required skills" in JOBS_DF.columns:
    JOBS_DF.rename(columns={"required skills": "required_skills"}, inplace=True)
elif "skills" in JOBS_DF.columns:
    JOBS_DF.rename(columns={"skills": "required_skills"}, inplace=True)

# Ensure required columns exist
if "job_title" not in JOBS_DF.columns or "required_skills" not in JOBS_DF.columns:
    raise ValueError("Dataset must have 'Job Title' and 'Required Skills' columns!")

# Drop rows with missing job_title
JOBS_DF = JOBS_DF.dropna(subset=["job_title"])


# -------------------------------
# Skill Matching with fuzzy logic
# -------------------------------
def skill_match(user_skills, job_skills):
    matches = []
    for us in user_skills:
        for js in job_skills:
            ratio = SequenceMatcher(None, us.lower().strip(), js.lower().strip()).ratio()
            if ratio > 0.6:  # similarity threshold
                matches.append(js)
    return matches


def recommend_jobs(user_skills, top_n=5):
    user_skills = [s.lower().strip() for s in user_skills]
    recommendations = []

    for _, row in JOBS_DF.iterrows():
        job_title = str(row["job_title"]).strip()
        job_skills = [s.strip().lower() for s in str(row["required_skills"]).split(",") if s.strip()]

        matched = skill_match(user_skills, job_skills)
        missing = list(set(job_skills) - set(matched))

        if matched:
            score = round(len(matched) / len(job_skills) * 100, 2)
            recommendations.append({
                "title": job_title,
                "matched_skills": matched,
                "missing_skills": missing,
                "score": score
            })

    # Sort by best match
    recommendations = sorted(recommendations, key=lambda x: x["score"], reverse=True)

    return recommendations[:top_n]



def find_skill_gap(user_skills, required_skills):
    """
    Compare user's skills with job's required skills.
    Returns a list of missing skills.
    """
    missing = [skill for skill in required_skills if skill.lower() not in [s.lower() for s in user_skills]]
    return missing
