from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.http import JsonResponse
from django.contrib import messages
from django import forms
from .forms import SignupForm, LoginForm, ResumeUploadForm

import random

from .models import Resume, Skill, Job, SkillGap, RoadmapItem, UserProfile, Feedback
from .nlp_utils import extract_text_from_resume, extract_skills_from_text
from .ml_utils import find_skill_gap
from .roadmap_utils import save_roadmap_items

from urllib.parse import unquote

from .utils import find_skill_gap
from .utils import recommend_jobs, JOBS_DF


def index(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    return render(request, "index.html")


def dashboard(request):
    return render(request, "dashboard.html")


def signup_view(request):
    if request.method == "POST":
        form = SignupForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            email = form.cleaned_data['email']
            password = form.cleaned_data['password']
            mobile = form.cleaned_data['mobile']
            address = form.cleaned_data['address']

            # Check if username exists
            if User.objects.filter(username=username).exists():
                messages.error(request, "Username already exists")
                return redirect('signup')

            # Create user
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password
            )

            # Create profile
            profile, created = UserProfile.objects.get_or_create(user=user)
            profile.mobile = mobile
            profile.address = address
            profile.save()

            messages.success(request, "Account created successfully! Please log in.")
            return redirect('login')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = SignupForm()

    return render(request, 'signup.html', {'form': form})


def login_view(request):
    if request.method == "POST":
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']

            # Authenticate
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, "You are now logged in.")
                return redirect('dashboard')
            else:
                messages.error(request, "Invalid username or password.")
    else:
        form = LoginForm()

    return render(request, 'login.html', {'form': form})



def logout_view(request):
    logout(request)
    return redirect('index')




def upload_resume(request):
    if request.method == 'POST':
        form = ResumeUploadForm(request.POST, request.FILES)
        if form.is_valid():
            resume = form.save(commit=False)
            resume.user = request.user
            resume.save()

            # Extract text
            file_path = resume.file.path
            extracted = extract_text_from_resume(file_path)
            resume.extracted_text = extracted
            resume.save()

            # Clear old skills for this user
            Skill.objects.filter(user=request.user).delete()

            # Extract skills again
            skills = extract_skills_from_text(extracted)

            if skills:
                for s in skills:
                    Skill.objects.create(user=request.user, name=s.strip())
            else:
                # No skills found
                messages.warning(request, "No skills were extracted from this resume. Please upload a clearer resume or add skills manually.")

            return redirect('extract_skills')
    else:
        form = ResumeUploadForm()
    return render(request, 'upload_resume.html', {'form': form})



def extract_skills(request):
    resume = Resume.objects.filter(user=request.user).last()
    if resume and resume.extracted_text:
        skills = extract_skills_from_text(resume.extracted_text)

        
        for s in skills:
            Skill.objects.get_or_create(user=request.user, name=s)

        return render(request, 'skills.html', {'skills': skills})
    else:
        return render(request, 'skills.html', {'skills': []})



def recommend_jobs_view(request):
    # Always fetch latest resume for this user
    resume = Resume.objects.filter(user=request.user).last()

    # Get skills freshly extracted from latest resume
    user_skills = []
    if resume and resume.extracted_text:
        user_skills = list(Skill.objects.filter(user=request.user).values_list("name", flat=True))
        user_skills = [s.lower().strip() for s in user_skills]

    # Case 1: No skills extracted in latest resume
    if not user_skills:
        recommendations = [{
            "title": "No Skills Extracted",
            "matched_skills": [],
            "missing_skills": ["Take some data and learn these skills"],
            "score": 0
        }]
        messages.warning(request, "No skills were extracted from your resume. Please upload a valid resume or start learning new skills.")
        return render(request, "recommend_jobs.html", {
            "user_skills": [],
            "recommendations": recommendations,
        })

    # Case 2: Skills exist → generate recommendations
    recommendations = recommend_jobs(user_skills)

    # Case 3: If skills exist but no job matched
    if not recommendations:
        recommendations = [{
            "title": "No Matching Jobs",
            "matched_skills": user_skills,
            "missing_skills": ["Explore and learn more skills"],
            "score": 0
        }]
        messages.info(request, "No matching jobs found with your current skills. Try learning more skills.")
    else:
        # ✅ Check if all scores are 100
        if all(job["score"] == 100 for job in recommendations):
            messages.success(request, "🎉 Great! You already qualify for these jobs with 100% match.")

    return render(request, "recommend_jobs.html", {
        "user_skills": user_skills,
        "recommendations": recommendations,
    })


def skill_gap_analysis(request, job_id=None):
    """
    Job-specific or general skill gap analysis.
    """
    # Get user's skills
    user_skills = list(Skill.objects.filter(user=request.user).values_list("name", flat=True))

    if job_id:
        # Job-specific gap
        job = Job.objects.get(id=job_id)
        missing = find_skill_gap(user_skills, job.required_skills)

        # Save or update gap
        SkillGap.objects.update_or_create(
            user=request.user,
            job=job,
            defaults={'missing_skills': ", ".join(missing)}
        )

        context = {
            'job': job,
            'user_skills': user_skills,
            'missing_skills': missing
        }

    else:
        # General gap (no job selected)
        all_jobs = Job.objects.all()
        job_gaps = []
        for job in all_jobs:
            missing = find_skill_gap(user_skills, job.required_skills)
            if missing:
                job_gaps.append({
                    'job': job,
                    'missing_skills': missing
                })

                # Save or update SkillGap for each job
                SkillGap.objects.update_or_create(
                    user=request.user,
                    job=job,
                    defaults={'missing_skills': ", ".join(missing)}
                )

        context = {
            'user_skills': user_skills,
            'job_gaps': job_gaps
        }

    return render(request, 'skill_gap.html', context)

def general_skill_gap_analysis(request):
    # Get user's skills from resume
    resume = Resume.objects.filter(user=request.user).last()
    if not resume or not resume.extracted_text:
        messages.error(request, "Please upload a resume first.")
        return redirect('upload_resume')
    
    # Extract skills from resume text
    user_skills = list(Skill.objects.filter(user=request.user).values_list("name", flat=True))
    
    # For demonstration, compare with all job required skills
    all_jobs = Job.objects.all()
    job_gaps = []

    for job in all_jobs:
        missing = find_skill_gap(user_skills, job.required_skills)
        if missing:
            job_gaps.append({
                "job": job,
                "missing_skills": missing
            })
    
    return render(request, 'general_skill_gap.html', {
        'user_skills': user_skills,
        'job_gaps': job_gaps
    })



def toggle_status(request, item_id):
    item = RoadmapItem.objects.get(id=item_id, user=request.user)
    item.status = not item.status
    item.save()
    return JsonResponse({"status": "success", "new_status": item.status})



class FeedbackForm(forms.ModelForm):
    class Meta:
        model = Feedback
        fields = ["rating", "comments"]


def feedback_view(request):
    if request.method == "POST":
        form = FeedbackForm(request.POST)
        if form.is_valid():
            feedback = form.save(commit=False)
            feedback.user = request.user
            feedback.save()
            return redirect("dashboard")
    else:
        form = FeedbackForm()
    return render(request, "feedback.html", {"form": form})


def generate_roadmap(request, job_title):
    # Decode job title (fixes %2520 issue)
    job_title = unquote(job_title)

    # Match against job dataframe
    job = JOBS_DF[JOBS_DF["job_title"].str.lower() == job_title.lower()]
    if job.empty:
        messages.error(request, f"No roadmap found for {job_title}.")
        return render(request, "roadmap.html", {
            "job_title": job_title,
            "roadmap": []
        })

    job = job.iloc[0]
    required_skills = [s.strip().lower() for s in str(job["required_skills"]).split(",") if s.strip()]

    user_skills = list(Skill.objects.filter(user=request.user).values_list("name", flat=True))
    user_skills = [s.lower().strip() for s in user_skills]

    roadmap = []
    for skill in required_skills:
        if skill not in user_skills:
            roadmap.append({
                "skill": skill,
                "status": "Pending – Learn this skill",
                "hours": "15–20 hours",
                "reference": f"https://www.google.com/search?q=learn+{skill}"
            })
        else:
            roadmap.append({
                "skill": skill,
                "status": "Completed",
                "hours": "0 hours",
                "reference": None
            })

    return render(request, "roadmap.html", {
        "job_title": job_title,
        "roadmap": roadmap
    })
