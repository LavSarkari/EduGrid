from django.urls import path
from . import views
from .pdf_export import export_timetable_pdf_view
from .excel_export import export_timetable_excel_view
from . import teacher_views

urlpatterns = [
    # Multi-timetable generation
    path('generate-alternatives/', views.generate_multiple_timetables, name='generate-multiple-timetables'),
    path('check-conflicts/', views.check_generation_conflicts, name='check-conflicts'),
    path('<int:timetable_id>/approve/', views.approve_timetable_alternative, name='approve-timetable'),
    path('<int:timetable_id>/analytics/', views.get_timetable_analytics, name='timetable-analytics'),
    
    # Teacher-specific endpoints
    path('teacher/my-schedule/', teacher_views.get_teacher_schedule, name='teacher-schedule'),
    path('teacher/weekly-schedule/', teacher_views.get_teacher_weekly_schedule, name='teacher-weekly'),
    path('teacher/workload-stats/', teacher_views.get_teacher_workload_stats, name='teacher-workload'),
    
    # Export
    path('<int:timetable_id>/export/pdf/', export_timetable_pdf_view, name='export-timetable-pdf'),
    path('<int:timetable_id>/export/excel/', export_timetable_excel_view, name='export-timetable-excel'),
    
    # List and details
    path('', views.list_timetables, name='list-timetables'),
    path('<int:timetable_id>/', views.get_timetable_details, name='timetable-details'),
]
