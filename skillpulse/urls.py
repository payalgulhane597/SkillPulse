from django.contrib import admin
from django.urls import path
from insights import views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", views.dashboard, name="dashboard"),
    path("skill-gap/", views.skill_gap, name="skill_gap"),
    path("upload/", views.upload_dataset, name="upload_dataset"),
    path("resume-analyzer/", views.resume_analyzer, name="resume_analyzer"),
]
