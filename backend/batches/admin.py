from django.contrib import admin
from .models import Batch


@admin.register(Batch)
class BatchAdmin(admin.ModelAdmin):
    list_display = ('code', 'program', 'year', 'section')
    list_filter = ('year', 'program')
    search_fields = ('code', 'program')

