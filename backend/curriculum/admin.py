from django.contrib import admin
from .models import Curriculum


@admin.register(Curriculum)
class CurriculumAdmin(admin.ModelAdmin):
    list_display = ('course_id', 'year', 'semester', 'subject', 'is_core', 'credits')
    list_filter = ('year', 'semester', 'is_core', 'course_id')
    search_fields = ('subject__name',)

