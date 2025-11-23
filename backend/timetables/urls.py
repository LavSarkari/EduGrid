from django.urls import path
from . import views
from .pdf_export import export_timetable_pdf_view
from .excel_export import export_timetable_excel_view

urlpatterns = [
    # Multi-timetable generation
    path('generate-alternatives/', views.generate_multiple_timetables, name='generate-multiple-timetables'),
    path('check-conflicts/', views.check_generation_conflicts, name='check-conflicts'), # Added conflict check endpoint
    path('<int:timetable_id>/approve/', views.approve_timetable_alternative, name='approve-timetable'),
    path('<int:timetable_id>/analytics/', views.get_timetable_analytics, name='timetable-analytics'),
    
    # Export
    path('<int:timetable_id>/export/pdf/', export_timetable_pdf_view, name='export-timetable-pdf'),
    path('<int:timetable_id>/export/excel/', export_timetable_excel_view, name='export-timetable-excel'),
    
    # List and details
    path('', views.list_timetables, name='list-timetables'),
    path('<int:timetable_id>/', views.get_timetable_details, name='timetable-details'),
]
