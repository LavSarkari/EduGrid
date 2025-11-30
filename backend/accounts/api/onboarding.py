"""
HoD Onboarding API endpoints
"""
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from accounts.models import User
from batches.models import Batch
from rooms.models import Room
from faculty.models import Faculty, FacultySubject
from subjects.models import Subject
from curriculum.models import Curriculum
from universities.models import Department


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def submit_onboarding_data(request):
    """
    Submit HoD onboarding data
    This is called after HoD logs in for the first time
    """
    if request.user.role != 'hod':
        return Response(
            {'detail': 'Only HoD can submit onboarding data'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    if request.user.onboarding_completed:
        return Response(
            {'detail': 'Onboarding already completed'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        department = Department.objects.get(hod=request.user)
    except Department.DoesNotExist:
        return Response(
            {'detail': 'Department not found for this HoD'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    data = request.data
    
    # Step 1: Basic Department Info
    num_batches = data.get('num_batches', 0)
    num_classrooms = data.get('num_classrooms', 0)
    
    # Step 2: Batch Details
    # Create batches for all years based on section templates
    batches_data = data.get('batches', [])
    course = department.course
    
    if course:
        # Clear existing batches for this department/course to prevent duplicates on re-submission
        Batch.objects.filter(department=department, course=course).delete()
        
        duration_years = course.duration_years
        for batch_info in batches_data:
            section = batch_info.get('section', '')
            section_code_base = batch_info.get('code', f'SECTION-{section}')
            program = batch_info.get('program', '')
            student_count = batch_info.get('student_count', 0)
            
            # Create batch for each year
            for year in range(1, duration_years + 1):
                batch_code = f'Y{year}-{section}'  # Y1-A, Y2-A, etc.
                Batch.objects.update_or_create(
                    code=batch_code,
                    department=department,
                    defaults={
                        'program': program,
                        'year': year,
                        'section': section,
                        'student_count': student_count,
                        'course': course,
                    }
                )
    else:
        # Fallback: create batches as provided (for backward compatibility)
        for batch_info in batches_data:
            Batch.objects.update_or_create(
                code=batch_info['code'],
                department=department,
                defaults={
                    'program': batch_info.get('program', ''),
                    'year': batch_info.get('year', 1),
                    'section': batch_info['section'],
                    'student_count': batch_info.get('student_count', 0),
                    'course': department.course if department.course else None,
                }
            )
    
    # Step 3: Classroom Details
    classrooms_data = data.get('classrooms', [])
    for room_info in classrooms_data:
        Room.objects.update_or_create(
            code=room_info['code'],
            university=department.university,
            defaults={
                'capacity': room_info['capacity'],
                'room_type': room_info.get('room_type', 'Lecture'),
                'department': department if not room_info.get('is_shared', False) else None,
            }
        )
    
    # Step 4: Faculty Details
    faculty_data = data.get('faculty', [])
    for faculty_info in faculty_data:
        email = faculty_info.get('email', '').strip().lower() if faculty_info.get('email') else None
        
        # Email is required for faculty
        if not email:
            return Response(
                {'detail': f'Email is required for faculty member: {faculty_info.get("name", "Unknown")}'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        faculty = None

        # Try matching existing faculty by email first to avoid uniqueness errors
        if email:
            faculty = Faculty.objects.filter(email=email, department=department).first()
            if faculty:
                faculty.faculty_id = faculty_info['faculty_id']

        if faculty:
            faculty.name = faculty_info['name']
            faculty.rank = faculty_info.get('rank', 'lecturer')
            faculty.department = department
            faculty.subject = faculty_info.get('primary_subject', '')
            faculty.email = email  # Ensure email is set
            faculty.save()
        else:
            faculty, created = Faculty.objects.update_or_create(
                faculty_id=faculty_info['faculty_id'],
                department=department,
                defaults={
                    'name': faculty_info['name'],
                    'email': email,
                    'rank': faculty_info.get('rank', 'lecturer'),
                    'subject': faculty_info.get('primary_subject', ''),
                }
            )
            
            # Create User account if it doesn't exist
            if email:
                user_created = False
                user = User.objects.filter(email=email).first()
                if not user:
                    username = email.split('@')[0]
                    # Ensure username uniqueness
                    base_username = username
                    counter = 1
                    while User.objects.filter(username=username).exists():
                        username = f"{base_username}{counter}"
                        counter += 1
                        
                    # Split name into first and last name
                    name_parts = faculty_info['name'].split(' ', 1)
                    first_name = name_parts[0]
                    last_name = name_parts[1] if len(name_parts) > 1 else ''

                    user = User.objects.create_user(
                        username=username,
                        email=email,
                        password='TeacherPassword123!',
                        role='teacher',
                        first_name=first_name,
                        last_name=last_name
                    )
                    user_created = True
                
                # Link User to Faculty
                if not faculty.user:
                    faculty.user = user
                    if user_created:
                        faculty.plain_text_password = 'TeacherPassword123!'
                    faculty.save()

        # Link subjects to faculty
        subjects_taught = faculty_info.get('subjects_taught', [])
        primary_subject_name = faculty_info.get('primary_subject', '')
        for subject_name in subjects_taught:
            # Create subject - make it university-specific and department-owned
            subject, _ = Subject.objects.get_or_create(
                name=subject_name,
                university=department.university,
                defaults={
                    'code': subject_name.upper().replace(' ', '_')[:50],
                    'department': department
                }
            )
            FacultySubject.objects.get_or_create(
                faculty=faculty,
                subject=subject,
                defaults={'is_primary': subject_name == primary_subject_name}
            )
    
    # Step 5: Curriculum (Year-wise Subjects)
    curriculum_data = data.get('curriculum', [])
    for curr_info in curriculum_data:
        year = curr_info['year']
        semester = curr_info.get('semester', 1)
        subjects = curr_info.get('subjects', [])

        # subjects may be a list of names (legacy) or a list of objects { name, credits }
        for subject_item in subjects:
            if isinstance(subject_item, dict):
                subject_name = subject_item.get('name')
                credits = subject_item.get('credits', curr_info.get('credits', 3))
            else:
                subject_name = subject_item
                credits = curr_info.get('credits', 3)

            if not subject_name:
                continue

            # Create subject - make it university-specific and department-owned
            subject, _ = Subject.objects.get_or_create(
                name=subject_name,
                university=department.university,
                defaults={
                    'code': subject_name.upper().replace(' ', '_')[:50],
                    'department': department
                }
            )
            if department.course:
                Curriculum.objects.update_or_create(
                    course=department.course,
                    year=year,
                    semester=semester,
                    subject=subject,
                    defaults={
                        'is_core': curr_info.get('is_core', True),
                        'credits': credits,
                    }
                )
    
    # Mark onboarding as completed
    request.user.onboarding_completed = True
    request.user.save()
    
    return Response({
        'detail': 'Onboarding data submitted successfully',
        'onboarding_completed': True
    }, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_onboarding_status(request):
    """Get onboarding status for current user"""
    return Response({
        'onboarding_completed': request.user.onboarding_completed,
        'role': request.user.role
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_department_info(request):
    """Get department information for HoD"""
    if request.user.role != 'hod':
        return Response(
            {'detail': 'Only HoD can access this'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    try:
        department = Department.objects.get(hod=request.user)
        from universities.serializers import DepartmentSerializer
        return Response(DepartmentSerializer(department).data)
    except Department.DoesNotExist:
        return Response(
            {'detail': 'Department not found'},
            status=status.HTTP_404_NOT_FOUND
        )

