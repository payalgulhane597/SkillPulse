from django.contrib import admin
from .models import JobListing

@admin.register(JobListing)
class JobListingAdmin(admin.ModelAdmin):
    list_display = ("job_title", "company", "location", "experience")
    search_fields = ("job_title", "company", "location", "skills")
    list_filter = ("location",)
