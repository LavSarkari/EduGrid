from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.parsers import MultiPartParser
from django.http import HttpResponse
import pandas as pd
import io
from .services import ImportService
from faculty.models import Faculty, FacultySubject
from rooms.models import Room
from batches.models import Batch
from subjects.models import Subject
from universities.models import Department

class TemplateView(APIView):
    def get(self, request, import_type):
        template_data = ImportService.get_template_data(import_type)
        if not template_data:
            return Response({"error": "Invalid import type"}, status=status.HTTP_400_BAD_REQUEST)
        
        # Create a DataFrame and export to CSV
        df = pd.DataFrame(template_data['sample'])
        
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = f'attachment; filename="{import_type}_template.csv"'
        df.to_csv(path_or_buf=response, index=False)
        return response

class PreviewView(APIView):
    parser_classes = [MultiPartParser]

    def post(self, request, import_type):
        file_obj = request.FILES.get('file')
        if not file_obj:
            return Response({"error": "No file provided"}, status=status.HTTP_400_BAD_REQUEST)
        
        file_name = file_obj.name
        if file_name.endswith('.csv'):
            file_type = 'csv'
        elif file_name.endswith('.xlsx'):
            file_type = 'xlsx'
        else:
            return Response({"error": "Unsupported file format. Use CSV or Excel."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            data = ImportService.parse_file(file_obj, file_type)
            return Response({"data": data, "count": len(data)})
        except ValueError as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

class ConfirmView(APIView):
    def post(self, request, import_type):
        data = request.data.get('data')
        if not data:
            return Response({"error": "No data provided"}, status=status.HTTP_400_BAD_REQUEST)
        
        user = request.user
        university = user.university
        
        # Determine department for HOD
        department = None
        if user.role == 'hod':
            department = user.managed_departments.first()
            if not department:
                # Fallback: try to find department where user is faculty
                faculty_profile = user.faculty_profile.first() if hasattr(user, 'faculty_profile') else None
                if faculty_profile:
                    department = faculty_profile.department
        
        try:
            count = 0
            created_items = []
            errors = []

            if import_type == 'faculty':
                for i, item in enumerate(data):
                    try:
                        email = item.get('email')
                        if not email:
                            errors.append(f"Row {i+1}: Email is required")
                            continue
                            
                        if Faculty.objects.filter(email=email).exists():
                            # Skip or update? For now skip existing
                            continue

                        faculty = Faculty.objects.create(
                            name=item.get('name'),
                            email=email,
                            faculty_id=item.get('faculty_id', f"FAC-{i}"),
                            rank=item.get('rank', 'Lecturer'),
                            department=department,
                            user=None # User account not created automatically yet
                        )
                        
                        # Handle primary subject if provided
                        primary_subject_name = item.get('primary_subject')
                        if primary_subject_name and university:
                            subject = Subject.objects.filter(name__iexact=primary_subject_name, university=university).first()
                            if subject:
                                FacultySubject.objects.create(
                                    faculty=faculty,
                                    subject=subject,
                                    is_primary=True
                                )
                        
                        count += 1
                        created_items.append(faculty.id)
                    except Exception as e:
                        errors.append(f"Row {i+1}: {str(e)}")

            elif import_type == 'rooms':
                for i, item in enumerate(data):
                    try:
                        code = item.get('code')
                        if not code:
                            errors.append(f"Row {i+1}: Code is required")
                            continue
                            
                        if Room.objects.filter(code=code, university=university).exists():
                            continue

                        Room.objects.create(
                            code=code,
                            capacity=item.get('capacity', 40),
                            room_type=item.get('room_type', 'Lecture'),
                            is_shared=item.get('is_shared', False),
                            department=department if not item.get('is_shared', False) else None,
                            university=university
                        )
                        count += 1
                    except Exception as e:
                        errors.append(f"Row {i+1}: {str(e)}")

            elif import_type == 'batches':
                for i, item in enumerate(data):
                    try:
                        code = item.get('code')
                        if not code:
                            errors.append(f"Row {i+1}: Code is required")
                            continue
                            
                        if Batch.objects.filter(code=code, department=department).exists():
                            continue

                        Batch.objects.create(
                            code=code,
                            program=item.get('program', department.course.name if department and department.course else 'Unknown'),
                            year=item.get('year', 1),
                            section=item.get('section', 'A'),
                            student_count=item.get('student_count', 0),
                            department=department,
                            university=university,
                            course=department.course if department else None
                        )
                        count += 1
                    except Exception as e:
                        errors.append(f"Row {i+1}: {str(e)}")

            elif import_type == 'subjects':
                for i, item in enumerate(data):
                    try:
                        name = item.get('name')
                        if not name:
                            errors.append(f"Row {i+1}: Name is required")
                            continue
                            
                        if Subject.objects.filter(name__iexact=name, university=university).exists():
                            continue

                        Subject.objects.create(
                            name=name,
                            code=item.get('code'),
                            credits=item.get('credits', 3),
                            lectures_per_week=item.get('lectures_per_week', 3),
                            is_lab=item.get('is_lab', False),
                            lab_duration=item.get('lab_duration', 0),
                            university=university
                        )
                        count += 1
                    except Exception as e:
                        errors.append(f"Row {i+1}: {str(e)}")
            
            return Response({
                "message": f"Successfully imported {count} items", 
                "count": count,
                "errors": errors
            })
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
