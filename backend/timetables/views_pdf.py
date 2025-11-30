from django.http import HttpResponse, HttpResponseNotFound
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from .models import Timetable

# Try to import the service
try:
    from .services.export_service import TimetableExportService
    SERVICE_IMPORT_ERROR = None
except Exception as e:
    TimetableExportService = None
    SERVICE_IMPORT_ERROR = str(e)
    print(f"CRITICAL ERROR: Failed to import TimetableExportService: {e}")

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def export_timetable_pdf(request, timetable_id):
    """
    Export a single timetable as PDF or XLSX.
    """
    print(f"DEBUG: export_timetable_pdf called with id={timetable_id}")
    
    if SERVICE_IMPORT_ERROR:
        print(f"DEBUG: Service import error: {SERVICE_IMPORT_ERROR}")
        return Response({'error': f'Service configuration error: {SERVICE_IMPORT_ERROR}'}, status=500)

    try:
        timetable = Timetable.objects.filter(id=timetable_id).first()
        if not timetable:
            print(f"DEBUG: Timetable {timetable_id} NOT FOUND")
            return HttpResponseNotFound('Timetable not found')
    except Exception as e:
        print(f"DEBUG: Error fetching timetable: {e}")
        return Response({'error': str(e)}, status=500)

    export_format = request.GET.get('format', 'pdf').lower()
    show_room = request.GET.get('show_room', 'true').lower() == 'true'
    
    if export_format not in ['pdf', 'xlsx']:
        return Response({'error': 'Invalid format. Use pdf or xlsx'}, status=400)

    try:
        file_content = TimetableExportService.get_export_file(timetable, export_format, show_room=show_room)
        
        content_type = 'application/pdf' if export_format == 'pdf' else 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        filename = f"timetable_{timetable.batch.code}_{timetable.semester}.{export_format}"
        
        response = HttpResponse(file_content, content_type=content_type)
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        return response
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        return Response({'error': str(e)}, status=500)
