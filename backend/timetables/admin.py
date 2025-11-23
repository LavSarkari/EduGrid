from django.contrib import admin
from .models import Timetable, TimetableCell


class TimetableCellInline(admin.TabularInline):
    model = TimetableCell
    extra = 0


@admin.register(Timetable)
class TimetableAdmin(admin.ModelAdmin):
    list_display = ('title', 'batch', 'owner', 'is_approved', 'is_active', 'created_at')
    list_filter = ('is_approved', 'is_active', 'created_at')
    search_fields = ('title', 'batch__code')
    inlines = [TimetableCellInline]


@admin.register(TimetableCell)
class TimetableCellAdmin(admin.ModelAdmin):
    list_display = ('timetable', 'day', 'period', 'subject', 'room', 'faculty')
    list_filter = ('day', 'period', 'timetable')

