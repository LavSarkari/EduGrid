from django.contrib import admin
from .models import Faculty


@admin.register(Faculty)
class FacultyAdmin(admin.ModelAdmin):
    list_display = ('faculty_id', 'name', 'subject', 'email')
    search_fields = ('name', 'faculty_id', 'subject', 'email')
    list_filter = ('subject',)

