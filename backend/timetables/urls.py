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
    path('delete/<int:timetable_id>/', views.delete_timetable, name='delete-timetable'),
    path('flush-all/', views.flush_all_timetables, name='flush-all-timetables'),
    
    path('<int:timetable_id>/analytics/', views.get_timetable_analytics, name='timetable-analytics'),
    path('<int:timetable_id>/cells/', views.get_timetable_cells, name='timetable-cells'),
    
    # Priority Queue Generation (NEW)
    path('priority-queue/generate/', views.generate_with_priority_queue, name='priority-queue-generate'),
    path('priority-queue/check-feasibility/', views.check_generation_feasibility, name='check-feasibility'),
    path('special-classes/', views.manage_special_classes, name='manage-special-classes'),
    path('special-classes/<int:special_class_id>/', views.special_class_detail, name='special-class-detail'),
    path('<int:timetable_id>/constraint-report/', views.get_constraint_report, name='constraint-report'),
    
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
