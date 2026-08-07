"""
URL configuration for career_recommendation project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from core import views


urlpatterns = [
    path('', views.index, name='index'),
    path('admin/', admin.site.urls),
    path('signup/', views.signup_view, name='signup'),
    path('logout/', views.logout_view, name='logout'),
    path('upload-resume/', views.upload_resume, name='upload_resume'),
    path('extract-skills/', views.extract_skills, name='extract_skills'),
    path('skill-gap/<int:job_id>/', views.skill_gap_analysis, name='skill_gap'),
    path('skill-gap-general/', views.general_skill_gap_analysis, name='general_skill_gap'),
    path("roadmap/<str:job_title>/", views.generate_roadmap, name="generate_roadmap"),
    path('toggle-status/<int:item_id>/', views.toggle_status, name='toggle_status'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path("login/", views.login_view, name="login"),
    path('feedback/', views.feedback_view, name='feedback'),
    path("recommend-jobs/", views.recommend_jobs_view, name="recommend_jobs"),

    
    
]
