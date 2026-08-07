from .models import RoadmapItem

def save_roadmap_items(user, job, missing_skills):
    week = 1
    for skill in missing_skills:
        resource = RESOURCES.get(skill, "Search online resources")
        RoadmapItem.objects.update_or_create(
            user=user,
            job=job,
            week=week,
            defaults={
                "topic": f"Learn {skill}",
                "hours": "6 hrs",
                "resources": resource,
                "verification": f"Quiz/Test on {skill}",
                "status": False
            }
        )
        week += 1

