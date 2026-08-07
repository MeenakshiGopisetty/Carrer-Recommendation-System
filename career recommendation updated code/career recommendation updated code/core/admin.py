from django.contrib import admin
from .models import UserProfile, Resume, Skill, Job, Recommendation, SkillGap, RoadmapItem, Feedback


admin.site.register(UserProfile)
admin.site.register(Resume)
admin.site.register(Skill)
admin.site.register(Job)
admin.site.register(Recommendation)
admin.site.register(SkillGap)
admin.site.register(Feedback)
admin.site.register(RoadmapItem)

