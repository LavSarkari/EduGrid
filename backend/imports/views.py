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
from curriculum.models import Curriculum
from students.services import process_student_elective_selection
from django.core.exceptions import ValidationError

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
                            
                        # Create or Update Subject
                        subject, created = Subject.objects.update_or_create(
                            name__iexact=name,
                            university=university,
                            defaults={
                                'name': name,
                                'code': item.get('code'),
                                'credits': item.get('credits', 3),
                                'lectures_per_week': item.get('lectures_per_week', 3),
                                'is_lab': item.get('is_lab', False),
                                'lab_duration': item.get('lab_duration', 0),
                                'is_elective': item.get('is_elective', False),
                                'basket_id': item.get('basket_id'),
                                'department': department # Assign to department if HOD
                            }
                        )
                        
                        # Create Curriculum Entry if semester/year provided
                        semester = item.get('semester')
                        year = item.get('year')
                        if semester and year and department and department.course:
                            Curriculum.objects.get_or_create(
                                course=department.course,
                                year=year,
                                semester=semester,
                                subject=subject,
                                defaults={
                                    'is_core': True, # Default to core
                                    'credits': subject.credits
                                }
                            )

                        count += 1
                    except Exception as e:
                        errors.append(f"Row {i+1}: {str(e)}")

            elif import_type == 'faculty_subjects':
                for i, item in enumerate(data):
                    try:
                        email = item.get('faculty_email')
                        subject_name = item.get('subject_name')
                        
                        if not email or not subject_name:
                            errors.append(f"Row {i+1}: Email and Subject Name are required")
                            continue
                            
                        faculty = Faculty.objects.filter(email=email).first()
                        if not faculty:
                            errors.append(f"Row {i+1}: Faculty with email {email} not found")
                            continue
                            
                        # Try to find subject (case insensitive)
                        subject = Subject.objects.filter(name__iexact=subject_name, university=university).first()
                        if not subject:
                            # Try global subjects
                            subject = Subject.objects.filter(name__iexact=subject_name, university__isnull=True).first()
                        
                        if not subject:
                            errors.append(f"Row {i+1}: Subject '{subject_name}' not found")
                            continue
                            
                        # Create Mapping
                        FacultySubject.objects.get_or_create(
                            faculty=faculty,
                            subject=subject,
                            defaults={
                                'is_primary': str(item.get('is_primary', 'False')).lower() == 'true'
                            }
                        )
                        count += 1
                    except Exception as e:
                        errors.append(f"Row {i+1}: {str(e)}")

            elif import_type == 'students':
                for i, item in enumerate(data):
                    try:
                        name = item.get('name')
                        roll_number = item.get('roll_number') or item.get('student_id')
                        email = item.get('email')
                        
                        if not name or not roll_number:
                            errors.append(f"Row {i+1}: Name and Roll Number are required")
                            continue
                            
                        # Generate Composite Username
                        # Format: UNI-DEPT-ROLL
                        uni_code = university.code if university else 'UNI'
                        dept_code = department.code if department else 'DEPT'
                        
                        # Sanitize
                        uni_code = uni_code.upper().strip()
                        dept_code = dept_code.upper().strip()
                        roll_clean = str(roll_number).strip()
                        
                        username = f"{uni_code}-{dept_code}-{roll_clean}"
                        
                        # Create User Account
                        from accounts.models import User
                        user_account = None
                        
                        # Check availability
                        if not User.objects.filter(username=username).exists():
                             user_account = User.objects.create_user(
                                username=username,
                                email=email, # Can be null if not provided
                                password='Student@123', # Default password
                                role='student',
                                first_name=name.split(' ')[0],
                                last_name=name.split(' ')[1] if ' ' in name else '',
                                university=university,
                            )
                        else:
                            # User exists, maybe update?
                            user_account = User.objects.get(username=username)
                            
                        # Create Student Profile
                        from students.models import Student
                        student_obj, created = Student.objects.update_or_create(
                            student_id=roll_clean,
                            university=university,
                            defaults={
                                'name': name,
                                'email': email,
                                'batch': None, # Ideally we should link batch if provided
                                # We need logic to find batch by code if provided in CSV
                            }
                        )
                        
                        # Link Batch if 'batch_code' in CSV
                        batch_code = item.get('batch_code') or item.get('class')
                        if batch_code and department:
                            from batches.models import Batch
                            batch = Batch.objects.filter(code=batch_code, department=department).first()
                            if batch:
                                student_obj.batch = batch
                                student_obj.save()
                        
                        count += 1
                    except Exception as e:
                        errors.append(f"Row {i+1}: {str(e)}")

            elif import_type == 'student_electives':
                # Expected format: student_id, then columns for basket IDs
                # Example: student_id, 101, 102
                # Values in columns are Subject Names or IDs
                
                for i, item in enumerate(data):
                    student_id = item.get('student_id')
                    if not student_id:
                        errors.append(f"Row {i+1}: student_id is required")
                        continue
                        
                    # specific keys to ignore
                    exclude_keys = ['student_id', 'name', 'email']
                    
                    for key, val in item.items():
                        if key in exclude_keys: continue
                        if not val: continue
                        
                        # Try to interpret key as Basket ID
                        basket_id = None
                        try:
                            # Handle "Basket 1" -> 1
                            clean_key = str(key).lower().replace('basket', '').replace('_', '').strip()
                            basket_id = int(clean_key)
                        except ValueError:
                            # Skip non-basket columns
                            continue
                            
                        # Value is Subject
                        subject_identifier = val
                        
                        try:
                            selection = process_student_elective_selection(
                                student_id=str(student_id),
                                subject_id=subject_identifier,
                                basket_id=basket_id
                            )
                            count += 1
                        except ValidationError as e:
                            errors.append(f"Row {i+1} (Basket {basket_id}): {e.message}")
                        except Exception as e:
                            errors.append(f"Row {i+1} (Basket {basket_id}): {str(e)}")
            
            return Response({
                "message": f"Successfully imported {count} items", 
                "count": count,
                "errors": errors
            })
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
