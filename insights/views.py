from django.contrib import messages
from django.shortcuts import render, redirect
from .services import dashboard_metrics, analyze_gap, import_csv
from pypdf import PdfReader
from io import BytesIO
def dashboard(request):
    return render(request, "insights/dashboard.html", dashboard_metrics())
def skill_gap(request):
    result = None
    if request.method == "POST":
        role = request.POST.get("target_role", "").strip()
        skills = request.POST.get("candidate_skills", "").strip()
        if role and skills:
            result = analyze_gap(role, skills)
        else:
            messages.error(request, "Enter a target role and at least one skill.")
    return render(request, "insights/skill_gap.html", {"result": result})

def upload_dataset(request):
    if request.method == "POST":
        uploaded = request.FILES.get("dataset")
        if not uploaded or not uploaded.name.lower().endswith(".csv"):
            messages.error(request, "Please choose a CSV file.")
        else:
            try:
                count = import_csv(uploaded)
                messages.success(request, f"Successfully imported {count} job listings.")
                return redirect("dashboard")
            except Exception as exc:
                messages.error(request, f"Could not import file: {exc}")
    return render(request, "insights/upload.html")
def resume_analyzer(request):
    result = None

    if request.method == "POST":
        uploaded = request.FILES.get("resume")
        job_description = request.POST.get("job_description", "").lower()

        if not uploaded or not uploaded.name.lower().endswith(".pdf"):
            messages.error(request, "Please upload a PDF resume.")
        elif not job_description.strip():
            messages.error(request, "Please enter a job description.")
        else:
            try:
                reader = PdfReader(BytesIO(uploaded.read()))
                resume_text = " ".join(
                    page.extract_text() or "" for page in reader.pages
                ).lower()

                skills = [
                    "java", "python", "django", "spring boot",
                    "hibernate", "sql", "mysql", "html", "css",
                    "javascript", "react", "rest api", "git",
                    "github", "aws", "pandas", "machine learning",
                    "data structures", "oops", "jdbc"
                ]

                resume_skills = [
                    skill for skill in skills if skill in resume_text
                ]

                required_skills = [
                    skill for skill in skills if skill in job_description
                ]

                matched = [
                    skill for skill in required_skills
                    if skill in resume_skills
                ]

                missing = [
                    skill for skill in required_skills
                    if skill not in resume_skills
                ]

                score = (
                    round(len(matched) / len(required_skills) * 100)
                    if required_skills else 0
                )

                result = {
                    "resume_skills": resume_skills,
                    "matched_skills": matched,
                    "missing_skills": missing,
                    "match_score": score,
                }

            except Exception as exc:
                messages.error(request, f"Could not analyze resume: {exc}")

    return render(
        request,
        "insights/resume_analyzer.html",
        {"result": result}
    )
