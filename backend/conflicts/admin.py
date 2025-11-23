from django.contrib import admin
from .models import Conflict


@admin.register(Conflict)
class ConflictAdmin(admin.ModelAdmin):
    list_display = ('timetable', 'conflict_type', 'is_resolved', 'day', 'period', 'created_at')
    list_filter = ('conflict_type', 'is_resolved', 'created_at')
    search_fields = ('timetable__title', 'description')
    readonly_fields = ('created_at', 'updated_at')

