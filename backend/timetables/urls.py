from django.urls import path
from django.http import HttpResponse
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.utils.text import slugify
import logging

from . import views
from . import views_export
from . import teacher_views
from .views_import import TimetableImportView
from .urls_edit import edit_urlpatterns

logger = logging.getLogger(__name__)

# PLAIN Django view with JWT auth handling
def export_timetable_direct(request, timetable_id):
    """Direct export implementation with JWT auth"""
    from .models import Timetable
    from .services.export_service import TimetableExportService
    from rest_framework_simplejwt.authentication import JWTAuthentication
    from rest_framework.exceptions import AuthenticationFailed
    
    # JWT Auth check
    jwt_auth = JWTAuthentication()
    try:
        # This returns (user, token) or raises AuthenticationFailed
        auth_result = jwt_auth.authenticate(request)
        if auth_result is None:
            return HttpResponse("Unauthorized - No valid token", status=401)
        user, token = auth_result
    except AuthenticationFailed as e:
        return HttpResponse(f"Unauthorized - {str(e)}", status=401)
    except Exception as e:
        return HttpResponse(f"Auth error - {str(e)}", status=401)
    
    try:
        timetable = Timetable.objects.get(id=timetable_id)
    except Timetable.DoesNotExist:
        return HttpResponse("Timetable not found", status=404)
    
    export_format = request.GET.get('format', 'pdf').lower().strip()
    if export_format not in ['pdf', 'xlsx']:
        return HttpResponse("Invalid format", status=400)
    
    try:
        file_content = TimetableExportService.get_export_file(timetable, export_format)
        
        # Generate clean filename: batch_code-semester.format
        batch_code = slugify(timetable.batch.code) if timetable.batch else 'timetable'
        semester = timetable.semester or 1
        filename = f"{batch_code}-sem{semester}.{export_format}"
        
        content_type = 'application/pdf' if export_format == 'pdf' else 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        
        response = HttpResponse(file_content, content_type=content_type)
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        response['Content-Length'] = len(file_content)
        return response
    except Exception as e:
        logger.exception(f"Export failed: {e}")
        return HttpResponse(f"Error: {e}", status=500)

urlpatterns = [
    # VERSION CHECK - if this returns "v2", new code is loaded
    path('version-check/', lambda request: HttpResponse("v2 - Fresh code loaded!")),
    
    # EXPORT MUST BE FIRST! (Before any pattern with <int:timetable_id>)
    path('export/<int:timetable_id>/', export_timetable_direct, name='export-single-timetable'),
    path('export/bulk/', views_export.export_bulk_timetables, name='export-bulk-timetables'),
    path('export/unified-master/', views_export.export_unified_master_timetable, name='export-unified-master'),
    path('export/me/', views.export_my_schedule, name='export-my-schedule'),
    path('import/', TimetableImportView.as_view(), name='import-timetable'),
    
    # Test routes
    path('test-export/<int:id>/', lambda request, id: HttpResponse(f"OK {id}")),
    
    # Multi-timetable generation
    path('generate-alternatives/', views.generate_multiple_timetables, name='generate-multiple-timetables'),
    path('check-conflicts/', views.check_generation_conflicts, name='check-conflicts'),
    path('<int:timetable_id>/approve/', views.approve_timetable_alternative, name='approve-timetable'),
    path('delete/<int:timetable_id>/', views.delete_timetable, name='delete-timetable'),
    path('flush-all/', views.flush_all_timetables, name='flush-all-timetables'),
    
    path('<int:timetable_id>/analytics/', views.get_timetable_analytics, name='timetable-analytics'),
    path('<int:timetable_id>/cells/', views.get_timetable_cells, name='timetable-cells'),
    
    # Priority Queue Generation
    path('priority-queue/generate/', views.generate_with_priority_queue, name='priority-queue-generate'),
    path('priority-queue/check-feasibility/', views.check_generation_feasibility, name='check-feasibility'),
    path('special-classes/', views.manage_special_classes, name='manage-special-classes'),
    path('special-classes/<int:special_class_id>/', views.special_class_detail, name='special-class-detail'),
    path('<int:timetable_id>/constraint-report/', views.get_constraint_report, name='constraint-report'),
    
    # Teacher endpoints
    path('teacher/my-schedule/', teacher_views.get_teacher_schedule, name='teacher-schedule'),
    path('teacher/weekly-schedule/', teacher_views.get_teacher_weekly_schedule, name='teacher-weekly'),
    path('teacher/workload-stats/', teacher_views.get_teacher_workload_stats, name='teacher-workload'),
    
    # Generic patterns (MUST BE LAST!)
    path('', views.list_timetables, name='list-timetables'),
    path('<int:timetable_id>/', views.get_timetable_details, name='timetable-details'),
]

urlpatterns += edit_urlpatterns
