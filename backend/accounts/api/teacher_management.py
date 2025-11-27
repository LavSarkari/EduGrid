"""
API endpoints for HOD to manage teachers/faculty
"""
from rest_framework import status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.contrib.auth import get_user_model
from django.db import transaction
from universities.models import Department
from faculty.models import Faculty
from accounts.serializers import UserSerializer, UserCreateSerializer
import logging

logger = logging.getLogger(__name__)

User = get_user_model()


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def list_teachers(request):
    """List all teachers in HOD's department"""
    if request.user.role != 'hod':
        return Response(
            {'detail': 'You do not have permission to perform this action.'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    try:
        # Get HOD's department
        department = Department.objects.get(hod=request.user)
    except Department.DoesNotExist:
        return Response(
            {'detail': 'No department assigned. Please contact administrator.'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    # Get all faculty in this department
    faculty_in_dept = Faculty.objects.filter(
        department=department
    ).select_related('user', 'department')
    
    teacher_data = []
    for faculty in faculty_in_dept:
        if faculty.user and faculty.user.role == 'teacher':
            # Check if this teacher is in multiple departments
            all_depts = Faculty.objects.filter(user=faculty.user).values_list('department__name', flat=True)
            
            teacher_data.append({
                **UserSerializer(faculty.user).data,
                'faculty_id': faculty.id,
                'departments': list(all_depts),
                'department_count': len(all_depts),
                'plain_text_password': faculty.plain_text_password,  # Include password for management
            })
    
    return Response(teacher_data)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def create_teacher(request):
    """
    Create a new teacher or assign existing teacher to this department
    
    Logic:
    1. Check if user with email already exists
    2. If exists and is a teacher:
       - Check if already in this department
       - If not, create new Faculty record for this department
       - Return success with "added to department" message
    3. If doesn't exist:
       - Create new User with role='teacher'
       - Create Faculty record linked to this department
       - Auto-assign university and department from HOD
    """
    try:
        if request.user.role != 'hod':
            return Response(
                {'detail': 'You do not have permission to perform this action.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        try:
            print(f"DEBUG: create_teacher user={request.user} id={request.user.id} role={request.user.role}")
            depts = Department.objects.filter(hod=request.user)
            print(f"DEBUG: managed departments count={depts.count()}")
            for d in depts:
                print(f"DEBUG: dept={d.name} id={d.id}")
                
            department = Department.objects.get(hod=request.user)
        except Department.DoesNotExist:
            debug_info = f"User: {request.user} (ID: {request.user.id}), Managed Depts: {Department.objects.filter(hod=request.user).count()}"
            print(f"DEBUG: {debug_info}")
            return Response(
                {'detail': f'No department assigned. Debug: {debug_info}'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        data = request.data.copy()
        
        # Validate required fields
        email = data.get('email', '').strip().lower()
        if not email:
            return Response(
                {'detail': 'Email is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Check if user already exists
        existing_user = User.objects.filter(email=email).first()
        
        if existing_user:
            # User exists - check if teacher and add to department
            if existing_user.role != 'teacher':
                return Response(
                    {'detail': f'A user with this email already exists with role: {existing_user.role}'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Check if already in this department
            existing_faculty = Faculty.objects.filter(
                user=existing_user,
                department=department
            ).first()
            
            if existing_faculty:
                return Response(
                    {
                        'detail': 'This teacher is already assigned to your department',
                        'faculty_id': existing_faculty.id,
                        'existing': True
                    },
                    status=status.HTTP_200_OK
                )
            
            # Create new Faculty record for this department
            with transaction.atomic():
                new_faculty = Faculty.objects.create(
                    user=existing_user,
                    name=existing_user.get_full_name() or existing_user.email,
                    email=existing_user.email,
                    department=department
                )
            
            return Response(
                {
                    'detail': f'Teacher added to your department successfully',
                    'faculty_id': new_faculty.id,
                    'user': UserSerializer(existing_user).data,
                    'added_to_department': True,
                    'existing_teacher': True
                },
                status=status.HTTP_200_OK
            )
        
        # User doesn't exist - create new teacher
        # Password is optional - auto-generate if not provided
        password = data.get('password')
        password2 = data.get('password2')
        
        # If password provided, validate it
        if password or password2:
            if not password or not password2:
                return Response(
                    {'detail': 'Both password and confirmation are required if providing password'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            if password != password2:
                return Response(
                    {'detail': 'Passwords do not match'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            if len(password) < 8:
                return Response(
                    {'detail': 'Password must be at least 8 characters long'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        else:
            # Auto-generate password
            import secrets
            password = secrets.token_urlsafe(10) + 'A1!'
            password2 = password
        
        # Prepare user data
        user_data = {
            'email': email,
            'username': data.get('username') or email.split('@')[0],
            'password': password,
            'password2': password2,
            'first_name': data.get('first_name', ''),
            'last_name': data.get('last_name', ''),
            'role': 'teacher',
            'university_id': request.user.university.id,  # Auto-assign from HOD
        }
        
        # Create user and faculty record in transaction
        with transaction.atomic():
            # Create user
            serializer = UserCreateSerializer(data=user_data)
            if not serializer.is_valid():
                return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
            
            user = serializer.save()
            
            # Create Faculty record with plain text password
            faculty = Faculty.objects.create(
                user=user,
                faculty_id=f"FAC-{user.id}",  # Generate faculty_id
                name=f"{user.first_name} {user.last_name}".strip() or user.email,
                email=user.email,
                department=department,
                plain_text_password=password  # Store plain text password
            )
        
        return Response(
            {
                'detail': 'Teacher created successfully',
                'faculty_id': faculty.id,
                'user': UserSerializer(user).data,
                'credentials': {
                    'email': email,
                    'password': password
                }
            },
            status=status.HTTP_201_CREATED
        )
    except Exception as e:
        import traceback
        traceback.print_exc()
        return Response({'detail': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['PUT', 'PATCH'])
@permission_classes([permissions.IsAuthenticated])
def update_teacher(request, faculty_id):
    """Update teacher details including password"""
    if request.user.role != 'hod':
        return Response(
            {'detail': 'You do not have permission to perform this action.'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    try:
        department = Department.objects.get(hod=request.user)
    except Department.DoesNotExist:
        return Response(
            {'detail': 'No department assigned'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    try:
        faculty = Faculty.objects.get(id=faculty_id, department=department)
    except Faculty.DoesNotExist:
        return Response(
            {'detail': 'Teacher not found in your department'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    if not faculty.user:
        return Response(
            {'detail': 'No user account linked to this faculty'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    data = request.data.copy()
    
    # Update user fields
    user = faculty.user
    if 'first_name' in data:
        user.first_name = data['first_name']
    if 'last_name' in data:
        user.last_name = data['last_name']
    if 'email' in data:
        email = data['email'].strip().lower()
        if User.objects.filter(email=email).exclude(id=user.id).exists():
            return Response(
                {'detail': 'Email already in use'},
                status=status.HTTP_400_BAD_REQUEST
            )
        user.email = email
    
    # Handle password change if provided
    if 'new_password' in data and data['new_password']:
        new_password = data['new_password']
        if len(new_password) < 8:
            return Response(
                {'detail': 'Password must be at least 8 characters long'},
                status=status.HTTP_400_BAD_REQUEST
            )
        user.set_password(new_password)
        faculty.plain_text_password = new_password  # Update plain text password
    
    user.save()
    
    # Update faculty name and email
    faculty.name = f"{user.first_name} {user.last_name}".strip() or user.email
    faculty.email = user.email
    faculty.save()
    
    return Response({
        **UserSerializer(user).data,
        'plain_text_password': faculty.plain_text_password
    })


@api_view(['DELETE'])
@permission_classes([permissions.IsAuthenticated])
def remove_teacher_from_department(request, faculty_id):
    """
    Remove teacher from this department only
    If teacher is in other departments, just remove from this one
    If this is the only department, deactivate user account
    """
    if request.user.role != 'hod':
        return Response(
            {'detail': 'You do not have permission to perform this action.'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    try:
        department = Department.objects.get(hod=request.user)
    except Department.DoesNotExist:
        return Response(
            {'detail': 'No department assigned'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    try:
        faculty = Faculty.objects.get(id=faculty_id, department=department)
    except Faculty.DoesNotExist:
        return Response(
            {'detail': 'Teacher not found in your department'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    user = faculty.user
    
    # Check if teacher is in other departments
    other_depts_count = Faculty.objects.filter(user=user).exclude(id=faculty_id).count()
    
    if other_depts_count > 0:
        # Teacher is in other departments, just delete this Faculty record
        faculty.delete()
        return Response({
            'detail': 'Teacher removed from your department. They are still active in other departments.',
            'still_active': True
        })
    else:
        # This is the only department, deactivate user
        faculty.delete()
        if user:
            user.is_active = False
            user.save()
        return Response({
            'detail': 'Teacher removed and account deactivated',
            'still_active': False
        })
