from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from .services.import_service import TimetableImportService

class TimetableImportView(APIView):
    parser_classes = (MultiPartParser, FormParser, JSONParser)

    def post(self, request, *args, **kwargs):
        """
        Handles both preview (file upload) and confirm (JSON data) actions.
        """
        action = request.data.get('action', 'preview')
        department_id = request.user.faculty_profile.department.id # Assuming user is HOD/Faculty

        service = TimetableImportService(department_id)

        if action == 'preview':
            if 'file' not in request.FILES:
                return Response({'error': 'No file provided'}, status=status.HTTP_400_BAD_REQUEST)
            
            try:
                file = request.FILES['file']
                data = service.parse_file(file)
                report = service.validate_data(data)
                return Response({'data': data, 'report': report})
            except Exception as e:
                return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

        elif action == 'confirm':
            try:
                data = request.data.get('data', [])
                mappings = request.data.get('mappings', {})
                enriched_data = request.data.get('enriched_data', {})
                
                result = service.execute_import(data, mappings, enriched_data)
                return Response(result)
            except Exception as e:
                return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

        return Response({'error': 'Invalid action'}, status=status.HTTP_400_BAD_REQUEST)

    def get(self, request):
        """
        Download the master import template for Data (Faculty, Subjects, Rooms, Batches).
        """
        import openpyxl
        from django.http import HttpResponse

        wb = openpyxl.Workbook()
        
        # 1. Faculty Sheet
        ws_faculty = wb.active
        ws_faculty.title = "Faculty"
        ws_faculty.append(['Name', 'Email', 'Rank', 'ID', 'Primary Subject'])
        ws_faculty.append(['Dr. Smith', 'smith@example.com', 'Professor', 'F001', 'Computer Science'])
        
        # 2. Subjects Sheet
        ws_subjects = wb.create_sheet("Subjects")
        ws_subjects.append(['Name', 'Code', 'Credits', 'Type', 'Lectures Per Week', 'Is Lab', 'Lab Duration'])
        ws_subjects.append(['Intro to CS', 'CS101', '3', 'Lecture', '3', 'No', '0'])
        ws_subjects.append(['CS Lab', 'CS101L', '1', 'Lab', '0', 'Yes', '2'])
        
        # 3. Rooms Sheet
        ws_rooms = wb.create_sheet("Rooms")
        ws_rooms.append(['Code', 'Capacity', 'Type'])
        ws_rooms.append(['L1', '60', 'Lecture'])

        # 4. Batches Sheet
        ws_batches = wb.create_sheet("Batches")
        ws_batches.append(['Code', 'Program', 'Year', 'Section', 'Count'])
        ws_batches.append(['CSE-2024-A', 'B.Tech CSE', '1', 'A', '60'])
        
        # 5. Curriculum Sheet
        ws_curriculum = wb.create_sheet("Curriculum")
        ws_curriculum.append(['Year', 'Semester', 'Subject Name', 'Credits'])
        ws_curriculum.append(['1', '1', 'Mathematics I', '4'])
        ws_curriculum.append(['1', '1', 'Physics', '3'])
        
        response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        response['Content-Disposition'] = 'attachment; filename=master_data_template.xlsx'
        
        wb.save(response)
        return response
