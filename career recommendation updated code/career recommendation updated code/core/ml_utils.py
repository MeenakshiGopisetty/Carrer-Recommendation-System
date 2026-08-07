def find_skill_gap(user_skills, job_skills):
    user_set = set([s.lower() for s in user_skills])
    job_set = set([s.lower() for s in job_skills.split(",")])
    missing = job_set - user_set
    return list(missing)
