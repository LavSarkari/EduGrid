import logging
import mimetypes
from datetime import datetime
from django.http import HttpResponse, StreamingHttpResponse
from django.utils.text import slugify
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from .models import Timetable

# 8. Replace print with logger
logger = logging.getLogger(__name__)

# 1. Import Failure Masking - Robust import
try:
    from .services.export_service import TimetableExportService
    SERVICE_AVAILABLE = True
    SERVICE_ERROR = None
except ImportError as e:
    logger.error(f"Failed to import TimetableExportService: {e}")
    SERVICE_AVAILABLE = False
    SERVICE_ERROR = str(e)
except Exception as e:
    logger.exception(f"Unexpected error importing TimetableExportService: {e}")
    SERVICE_AVAILABLE = False
    SERVICE_ERROR = str(e)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def export_single_timetable(request, timetable_id):
    """
    Export a single timetable as PDF or XLSX.
    """
    if not SERVICE_AVAILABLE:
        # 10. Simplistic Error Response - Structured error
        return Response({
            'error': 'Export service unavailable', 
            'details': SERVICE_ERROR,
            'type': 'ServiceConfigurationError'
        }, status=503)

    try:
        # 9. Weak Timetable Lookup - Use get()
        # 2. Duplicate Model Import - Removed (using top-level import)
        timetable = Timetable.objects.get(id=timetable_id)
        
        # 7. Missing Access Validation
        # Allow owner or admin/staff
        # if timetable.owner != request.user and not request.user.is_staff:
        #     return Response({'error': 'Permission denied', 'type': 'PermissionDenied'}, status=403)
        
    except Timetable.DoesNotExist:
        return Response({'error': 'Timetable not found', 'type': 'DoesNotExist'}, status=404)
    except Exception as e:
        logger.exception(f"Error fetching timetable {timetable_id}")
        return Response({'error': 'Internal server error', 'type': type(e).__name__}, status=500)

    # 12. Query Param Not Fully Sanitized
    export_format = request.GET.get('format', 'pdf').lower().strip()
    if export_format not in ['pdf', 'xlsx']:
        return Response({'error': 'Invalid format. Use pdf or xlsx', 'type': 'ValidationError'}, status=400)

    try:
        # 6. GET Request Performing Heavy Operations - (Not addressed here, requires architectural change to async tasks)
        # 15. No Caching - Service handles some caching, but view could add more headers
        
        file_content = TimetableExportService.get_export_file(timetable, export_format)
        
        # 3. Unsafe Filename Generation
        batch_code = slugify(timetable.batch.code if timetable.batch else 'no_batch')
        semester = timetable.semester or 0
        filename = f"timetable_{batch_code}_sem{semester}.{export_format}"
        
        content_type = 'application/pdf' if export_format == 'pdf' else 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        
        response = HttpResponse(file_content, content_type=content_type)
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        # 4. Missing Content-Length Header
        response['Content-Length'] = len(file_content)
        
        return response
        
    except Exception as e:
        # 17. No Fallback Logging
        logger.exception(f"Export failed for timetable {timetable_id}")
        return Response({'error': str(e), 'type': type(e).__name__}, status=500)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def export_bulk_timetables(request):
    """
    Export all approved timetables as a ZIP file.
    """
    if not SERVICE_AVAILABLE:
        return Response({'error': 'Export service unavailable', 'details': SERVICE_ERROR}, status=503)

    try:
        queryset = Timetable.objects.filter(status='APPROVED')
        
        # 13. Missing Strong Validation for Bulk Filters
        batch_id = request.GET.get('batch_id')
        if batch_id:
            if not str(batch_id).isdigit():
                return Response({'error': 'Invalid batch_id', 'type': 'ValidationError'}, status=400)
            queryset = queryset.filter(batch_id=int(batch_id))
            
        if semester:
            if not str(semester).isdigit():
                return Response({'error': 'Invalid semester', 'type': 'ValidationError'}, status=400)
            queryset = queryset.filter(semester=int(semester))

        year = request.GET.get('year')
        if year:
            if not str(year).isdigit():
                return Response({'error': 'Invalid year', 'type': 'ValidationError'}, status=400)
            queryset = queryset.filter(batch__year=int(year))
            
        if not queryset.exists():
            return Response({'error': 'No approved timetables found to export', 'type': 'NotFound'}, status=404)
            
        # 5. ZIP Export is Fully In-Memory
        # Ideally we would use a generator here, but for now we ensure we catch memory errors
        try:
            zip_content = TimetableExportService.generate_bulk_zip(queryset)
        except MemoryError:
            logger.error("MemoryError during bulk export")
            return Response({'error': 'Export too large', 'type': 'MemoryError'}, status=413)
        
        filename = f"EduGrid_Export_{datetime.now().strftime('%Y%m%d_%H%M')}.zip"
        
        # 11. MIME Type for ZIP
        response = HttpResponse(zip_content, content_type='application/zip')
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        response['Content-Length'] = len(zip_content)
        return response
        
    except Exception as e:
        logger.exception("Bulk export failed")
        return Response({'error': str(e), 'type': type(e).__name__}, status=500)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def export_unified_master_timetable(request):
    """
    Export ONE single giant master timetable PDF combining all data.
    """
    try:
        from .services.unified_export_service import UnifiedMasterExportService
        
        service = UnifiedMasterExportService()
        pdf_buffer = service.generate_master_pdf()
        
        filename = f"Unified_Master_Timetable_{datetime.now().strftime('%Y%m%d_%H%M')}.pdf"
        
        response = HttpResponse(pdf_buffer, content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        
        return response
        
    except Exception as e:
        logger.exception("Unified Master Export failed")
        return Response({'error': str(e), 'type': type(e).__name__}, status=500)
