# SkillPulse — Job Market Intelligence Platform

A Django + Pandas portfolio project for freshers. SkillPulse analyzes job-listing CSV files,
shows in-demand skills, compares a candidate's skills with a target role, and recommends
skills to learn next.

## Features
- Dashboard with job count, locations, role and skill insights
- CSV upload and validation using Pandas
- Skill demand ranking and role-wise skill analysis
- Personal skill-gap analyzer
- Sample dataset included
- Django admin and SQLite database

## Requirements
- Python 3.10+
- pip

## Run on Windows
```bash
cd SkillPulse
py -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
py manage.py migrate
py manage.py runserver
```
Open http://127.0.0.1:8000/

## CSV format
Required columns: `job_title`, `company`, `location`, `skills`
Optional columns: `experience`, `salary_min`, `salary_max`

Use `;` to separate skills in the skills column. Example:
`Python; Django; Pandas; SQL`

## Portfolio extension ideas
- Add login and saved skill profiles
- Connect a public job API
- Add charts with Chart.js
- Export a personalized learning roadmap as PDF
- Add a recommendation score based on skill overlap

## Note
The included dataset is synthetic demo data, not live job-market statistics.
