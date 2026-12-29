import pandas as pd
from pathlib import Path
from django.conf import settings
from .models import JobListing

DATASET_PATH = Path(settings.BASE_DIR) / "data" / "sample_jobs.csv"

def jobs_dataframe():
    """Load database records first; use the included sample CSV if DB is empty."""
    rows = list(JobListing.objects.values(
        "job_title", "company", "location", "skills", "experience",
        "salary_min", "salary_max"
    ))
    if rows:
        return pd.DataFrame(rows)
    if DATASET_PATH.exists():
        return pd.read_csv(DATASET_PATH).fillna("")
    return pd.DataFrame(columns=[
        "job_title", "company", "location", "skills", "experience",
        "salary_min", "salary_max"
    ])

def skill_counts(df):
    if df.empty or "skills" not in df:
        return pd.Series(dtype="int64")
    all_skills = (
        df["skills"].fillna("").astype(str)
        .str.split(";").explode().str.strip().str.lower()
    )
    all_skills = all_skills[all_skills.ne("")]
    return all_skills.value_counts().head(12)

def dashboard_metrics():
    df = jobs_dataframe()
    counts = skill_counts(df)
    role_counts = df["job_title"].value_counts().head(7) if not df.empty else pd.Series(dtype="int64")
    location_counts = df["location"].value_counts().head(6) if not df.empty else pd.Series(dtype="int64")
    return {
        "total_jobs": int(len(df)),
        "total_companies": int(df["company"].nunique()) if not df.empty else 0,
        "total_locations": int(df["location"].nunique()) if not df.empty else 0,
        "skills": [{"name": str(k).title(), "count": int(v)} for k, v in counts.items()],
        "roles": [{"name": str(k), "count": int(v)} for k, v in role_counts.items()],
        "locations": [{"name": str(k), "count": int(v)} for k, v in location_counts.items()],
    }

def analyze_gap(target_role, candidate_skills):
    df = jobs_dataframe()
    if df.empty:
        return {"matched": [], "missing": [], "match_percent": 0, "sample_size": 0}
    role_rows = df[df["job_title"].fillna("").str.contains(target_role, case=False, regex=False)]
    if role_rows.empty:
        role_rows = df
    required = set()
    for value in role_rows["skills"].fillna("").astype(str):
        required.update(s.strip().lower() for s in value.split(";") if s.strip())
    supplied = {s.strip().lower() for s in candidate_skills.split(",") if s.strip()}
    matched = sorted(required & supplied)
    missing = sorted(required - supplied)
    percent = round((len(matched) / len(required)) * 100) if required else 0
    return {
        "matched": [s.title() for s in matched],
        "missing": [s.title() for s in missing],
        "match_percent": percent,
        "sample_size": int(len(role_rows)),
    }

def import_csv(uploaded_file):
    """Validate and import a user CSV. Returns imported row count."""
    required = {"job_title", "company", "location", "skills"}
    df = pd.read_csv(uploaded_file)
    missing = required - set(df.columns)
    if missing:
        raise ValueError("Missing required columns: " + ", ".join(sorted(missing)))
    df = df.fillna("")
    JobListing.objects.all().delete()
    objects = []
    for _, row in df.iterrows():
        objects.append(JobListing(
            job_title=str(row["job_title"])[:160],
            company=str(row["company"])[:160],
            location=str(row["location"])[:120],
            skills=str(row["skills"]),
            experience=str(row.get("experience", ""))[:80],
            salary_min=int(row["salary_min"]) if str(row.get("salary_min", "")).strip() else None,
            salary_max=int(row["salary_max"]) if str(row.get("salary_max", "")).strip() else None,
        ))
    JobListing.objects.bulk_create(objects)
    return len(objects)
