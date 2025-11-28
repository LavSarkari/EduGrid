"""
URL routes for timetable editing endpoints.

These are NEW routes that will be included separately in the main urls.py.
They provide editing functionality without modifying existing routes.
"""

from django.urls import path
from . import views_edit

# Edit-specific URL patterns
edit_urlpatterns = [
    # Get available teachers for a slot
    path(
        '<int:timetable_id>/available-teachers/',
        views_edit.get_available_teachers,
        name='timetable-available-teachers'
    ),
    
    # Get available subjects
    path(
        '<int:timetable_id>/available-subjects/',
        views_edit.get_available_subjects,
        name='timetable-available-subjects'
    ),
    
    # Validate cell update (dry run)
    path(
        '<int:timetable_id>/cells/validate/',
        views_edit.validate_cell_update,
        name='timetable-validate-cell'
    ),
    
    # Update a specific cell
    path(
        '<int:timetable_id>/cells/<int:cell_id>/',
        views_edit.update_timetable_cell,
        name='timetable-update-cell'
    ),
    
    # Get teacher schedule
    path(
        '<int:timetable_id>/teacher-schedule/<int:teacher_id>/',
        views_edit.get_teacher_schedule,
        name='timetable-teacher-schedule'
    ),
]
