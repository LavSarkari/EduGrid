from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.core.exceptions import ValidationError
from .services import process_student_elective_selection
from .models import Student

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def select_elective(request):
    """
    Allow a student to select an elective for a specific basket.
    Input: { "basket_id": 101, "subject_id": 5 }
    """
    user = request.user
    
    # 1. Verify User Role
    if user.role != 'student':
        return Response(
            {'detail': 'Only students can perform this action.'},
            status=status.HTTP_403_FORBIDDEN
        )
        
    # 2. Extract Data
    basket_id = request.data.get('basket_id')
    subject_id = request.data.get('subject_id')
    
    if not basket_id or not subject_id:
        return Response(
            {'detail': 'basket_id and subject_id are required.'},
            status=status.HTTP_400_BAD_REQUEST
        )
        
    # 3. Resolve Student Profile
    # Problem: Logic ties Student Profile to User by composite username -> roll number
    # If username is "UNI-DEPT-ROLL", we extract ROLL
    try:
        # Assuming the standard composite format we implemented in Import
        parts = user.username.split('-')
        # Logic: If 3 parts, last part is roll. If 1 part, it is roll.
        roll_number = parts[-1] 
        
        # Find Student Profile
        # We must also match University to ensure no collision if 2 students have same roll '001'
        # user.university should be set during creation
        student = Student.objects.get(student_id=roll_number, university=user.university)
        
    except Student.DoesNotExist:
         return Response(
            {'detail': 'Student profile not found. Please contact admin.'},
            status=status.HTTP_404_NOT_FOUND
        )
    except Exception as e:
        return Response(
            {'detail': f'Error resolving profile: {str(e)}'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # 4. Process Selection
    try:
        selection = process_student_elective_selection(
            student_id=student.student_id,
            subject_id=subject_id,
            basket_id=basket_id
        )
        
        return Response({
            'detail': 'Elective selected successfully',
            'selection': {
                'subject': selection.subject.name,
                'basket_id': selection.basket_id
            }
        })
        
    except ValidationError as e:
        return Response({'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        return Response({'detail': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_available_electives(request):
    """
    Fetch all available electives grouped by basket for the student.
    """
    user = request.user
    
    if user.role != 'student':
        return Response(
            {'detail': 'Only students can view electives.'},
            status=status.HTTP_403_FORBIDDEN
        )
        
    try:
        from subjects.models import Subject
        
        # In a real scenario, we would filter by Student's Semester/Year/Course
        # For now, we fetch ALL electives available in the university for simplicity
        # or filter by the student's department if linked.
        
        electives = Subject.objects.filter(
            university=user.university, 
            is_elective=True,
            basket_id__isnull=False
        )
        
        # Group by Basket ID
        baskets = {}
        for subject in electives:
            if subject.basket_id not in baskets:
                baskets[subject.basket_id] = {
                    'id': subject.basket_id,
                    'name': f"Elective Basket {subject.basket_id}", # Placeholder name logic
                    'subjects': []
                }
            
            baskets[subject.basket_id]['subjects'].append({
                'id': subject.id,
                'name': subject.name,
                'code': subject.code,
                'seats': subject.max_capacity if hasattr(subject, 'max_capacity') else 60, # Default if field missing
                # Check actual seats logic later
            })
            
        return Response(list(baskets.values()))
        
    except Exception as e:
        return Response(
            {'detail': f'Error fetching electives: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
