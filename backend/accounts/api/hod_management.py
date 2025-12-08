"""
API endpoints for University Admin to manage HoDs
"""
from rest_framework import status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.contrib.auth import get_user_model
from universities.models import Department, Course
from accounts.serializers import UserSerializer, UserCreateSerializer
import secrets
import logging

logger = logging.getLogger(__name__)

User = get_user_model()


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def list_hods(request):
    """List all HoDs in the university admin's university"""
    if request.user.role != 'university_admin':
        return Response(
            {'detail': 'You do not have permission to perform this action.'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    hods = User.objects.filter(
        role='hod',
        university=request.user.university
    ).select_related('university', 'course')
    
    # Get department info for each HoD
    hod_data = []
    for hod in hods:
        try:
            dept = Department.objects.get(hod=hod)
            hod_data.append({
                **UserSerializer(hod).data,
                'department_id': dept.id,
                'department_name': dept.name,
                'department_code': dept.code,
                'course_id': dept.course.id if dept.course else None,
                'course_name': dept.course.name if dept.course else None,
            })
        except Department.DoesNotExist:
            hod_data.append({
                **UserSerializer(hod).data,
                'department_id': None,
                'department_name': None,
                'department_code': None,
                'course_id': None,
                'course_name': None,
            })
    
    return Response(hod_data)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def create_hod(request):
    """Create a new HoD user"""
    if request.user.role != 'university_admin':
        return Response(
            {'detail': 'You do not have permission to perform this action.'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    data = request.data.copy()
    data['role'] = 'hod'
    data['university_id'] = request.user.university.id  # Use _id for serializer compatibility
    
    # Validate department_id if provided
    department_id = data.get('department_id')
    department = None
    if department_id and department_id != '' and department_id != 'null':
        try:
            department = Department.objects.get(id=int(department_id), university=request.user.university)
            # Also set the course_id if the department has a course, for User model consistency
            if department.course:
                data['course_id'] = department.course.id
            else:
                data['course_id'] = None
        except (Department.DoesNotExist, ValueError, TypeError):
            return Response(
                {'detail': 'Invalid department ID or department does not belong to your university'},
                status=status.HTTP_400_BAD_REQUEST
            )
    else:
        data['course_id'] = None
    
    # Email is required
    if not data.get('email') or not data.get('email').strip():
        return Response(
            {'detail': 'Email is required'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Normalize email (lowercase, trim)
    data['email'] = data.get('email').strip().lower()
    
    # Check if email already exists
    if User.objects.filter(email=data['email']).exists():
        return Response(
            {'detail': 'A user with this email already exists'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Auto-fill sensible defaults when frontend provides minimal input
    # Ensure username exists
    if not data.get('username') and data.get('email'):
        data['username'] = str(data.get('email')).split('@')[0]

    # Ensure first/last name exist (allow empty strings)
    if 'first_name' not in data:
        data['first_name'] = ''
    if 'last_name' not in data:
        data['last_name'] = ''

    # If no password provided, generate a secure temporary password
    generated_password = None
    if not data.get('password'):
        # token_urlsafe yields at least alphanumeric; append a punctuation and digit to satisfy common validators
        generated_password = secrets.token_urlsafe(10) + 'A1!'
        data['password'] = generated_password
        data['password2'] = generated_password

    serializer = UserCreateSerializer(data=data)
    if serializer.is_valid():
        user = serializer.save()
        
        # Assign user as HOD of the department if provided
        if department:
            department.hod = user
            department.save()
            
        resp = UserSerializer(user).data
        if generated_password:
            # Return the initial password so the admin can share it with the HoD
            resp['initial_password'] = generated_password
        return Response(resp, status=status.HTTP_201_CREATED)
    # If validation failed, log errors for easier debugging and return them
    try:
        logger.error('HoD create validation errors: %s', serializer.errors)
    except Exception:
        # Fallback print if logger misconfigured in some environments
        print('HoD create validation errors:', serializer.errors)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['PUT', 'PATCH'])
@permission_classes([permissions.IsAuthenticated])
def update_hod(request, hod_id):
    """Update HoD user data"""
    if request.user.role != 'university_admin':
        return Response(
            {'detail': 'You do not have permission to perform this action.'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    try:
        hod = User.objects.get(id=hod_id, role='hod', university=request.user.university)
    except User.DoesNotExist:
        return Response(
            {'detail': 'HoD not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    data = request.data.copy()
    # Ensure university cannot be changed
    data['university_id'] = request.user.university.id  # Use _id for backward compatibility
    
    # Validate department_id if provided
    if 'department_id' in data:
        department_id = data.get('department_id')
        if department_id:
            try:
                department = Department.objects.get(id=department_id, university=request.user.university)
                # Update course_id for consistency if dept has course
                if department.course:
                    data['course_id'] = department.course.id
                else:
                    data['course_id'] = None
            except Department.DoesNotExist:
                return Response(
                    {'detail': 'Invalid department ID or department does not belong to your university'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        else:
            # If explicitly set to null/empty, clear course too
            data['course_id'] = None
    
    # Email validation for updates
    if 'email' in data:
        email = data.get('email', '').strip().lower()
        if not email:
            return Response(
                {'detail': 'Email is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        # Check if email already exists for another user
        if User.objects.filter(email=email).exclude(id=hod_id).exists():
            return Response(
                {'detail': 'A user with this email already exists'},
                status=status.HTTP_400_BAD_REQUEST
            )
        data['email'] = email
    
    serializer = UserSerializer(hod, data=data, partial=request.method == 'PATCH')
    if serializer.is_valid():
        user = serializer.save()
        
        # If department_id was in payload, update department assignment
        if 'department_id' in data:
            department_id = data.get('department_id')
            
            # First, remove this user from any department they currently lead in this university
            Department.objects.filter(hod=user, university=request.user.university).update(hod=None)
            
            if department_id:
                # Assign to new department
                try:
                    new_dept = Department.objects.get(id=department_id, university=request.user.university)
                    new_dept.hod = user
                    new_dept.save()
                except Department.DoesNotExist:
                    pass # Should have been caught by validation above
                    
        return Response(serializer.data)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['DELETE'])
@permission_classes([permissions.IsAuthenticated])
def delete_hod(request, hod_id):
    """Delete (deactivate) HoD user"""
    if request.user.role != 'university_admin':
        return Response(
            {'detail': 'You do not have permission to perform this action.'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    try:
        hod = User.objects.get(id=hod_id, role='hod', university=request.user.university)
    except User.DoesNotExist:
        return Response(
            {'detail': 'HoD not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    # Deactivate instead of deleting
    hod.is_active = False
    hod.save()
    
    # Remove HoD from department
    Department.objects.filter(hod=hod).update(hod=None)
    
    return Response({'detail': 'HoD deactivated successfully'})


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def assign_hod_to_department(request):
    """Assign HoD to a department"""
    if request.user.role != 'university_admin':
        return Response(
            {'detail': 'You do not have permission to perform this action.'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    hod_id = request.data.get('hod_id')
    department_id = request.data.get('department_id')
    
    if not hod_id or not department_id:
        return Response(
            {'detail': 'hod_id and department_id are required'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        hod = User.objects.get(id=hod_id, role='hod', university=request.user.university)
        dept = Department.objects.get(id=department_id, university=request.user.university)
    except User.DoesNotExist:
        return Response(
            {'detail': 'HoD not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    except Department.DoesNotExist:
        return Response(
            {'detail': 'Department not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    # Update HoD's course if department has a course
    if dept.course:
        hod.course = dept.course
        hod.save()
    
    # Assign HoD to department
    dept.hod = hod
    dept.save()
    
    return Response({'detail': 'HoD assigned to department successfully'})

