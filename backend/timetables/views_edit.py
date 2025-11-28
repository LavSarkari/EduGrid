"""
Edit-specific API views for timetable editing functionality.

These are NEW views separate from the main views.py file.
They provide endpoints for:
- Checking teacher availability
- Validating cell updates
- Updating timetable cells
- Getting conflict information

These views don't modify existing timetable generation logic.
"""

from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db import transaction
from django.shortcuts import get_object_or_404

from .models import Timetable, TimetableCell
from .serializers import TimetableCellSerializer
from .services.conflict_detector import TimetableConflictDetector
from .services.availability_checker import AvailabilityChecker
from faculty.models import Faculty
from subjects.models import Subject
from rooms.models import Room


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_available_teachers(request, timetable_id):
    """
    Get available and busy teachers for a specific time slot.
    
    Query Parameters:
        - day (required): Day of week (e.g., 'Mon')
        - period (required): Period number
        - subject_id (optional): Filter by subject teachable
    
    Returns:
        {
            "available": [list of available teachers],
            "busy": [list of busy teachers]
        }
    """
    try:
        timetable = get_object_or_404(Timetable, id=timetable_id)
        
        # Verify user owns this timetable (or is admin)
        if timetable.owner != request.user and not request.user.is_staff:
            return Response(
                {'error': 'You do not have permission to edit this timetable'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Get query parameters
        day = request.GET.get('day')
        period = request.GET.get('period')
        subject_id = request.GET.get('subject_id')
        
        if not day or not period:
            return Response(
                {'error': 'day and period are required parameters'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            period = int(period)
            subject_id = int(subject_id) if subject_id else None
        except ValueError:
            return Response(
                {'error': 'period and subject_id must be integers'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Get available teachers
        checker = AvailabilityChecker(timetable_id=timetable_id)
        result = checker.get_available_teachers(
            day=day,
            period=period,
            subject_id=subject_id,
            batch_id=timetable.batch_id
        )
        
        return Response(result, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_available_subjects(request, timetable_id):
    """
    Get subjects available for the timetable's batch and semester.
    
    Returns:
        {
            "subjects": [list of subjects with teacher counts]
        }
    """
    try:
        timetable = get_object_or_404(Timetable, id=timetable_id)
        
        # Verify user owns this timetable
        if timetable.owner != request.user and not request.user.is_staff:
            return Response(
                {'error': 'You do not have permission to view this timetable'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Get available subjects
        checker = AvailabilityChecker(timetable_id=timetable_id)
        subjects = checker.get_available_subjects()
        
        return Response({'subjects': subjects}, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def validate_cell_update(request, timetable_id):
    """
    Validate a proposed cell update without saving (dry run).
    
    Request Body:
        {
            "cell_id": int (optional, for updates),
            "day": str,
            "period": int,
            "teacher_id": int,
            "subject_id": int (optional),
            "room_id": int (optional)
        }
    
    Returns:
        {
            "valid": bool,
            "conflicts": [list of conflicts],
            "warnings": [list of warnings]
        }
    """
    try:
        timetable = get_object_or_404(Timetable, id=timetable_id)
        
        # Verify user owns this timetable
        if timetable.owner != request.user and not request.user.is_staff:
            return Response(
                {'error': 'You do not have permission to edit this timetable'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Get request data
        cell_id = request.data.get('cell_id')
        day = request.data.get('day')
        period = request.data.get('period')
        teacher_id = request.data.get('teacher_id')
        subject_id = request.data.get('subject_id')
        room_id = request.data.get('room_id')
        
        if not day or not period or not teacher_id:
            return Response(
                {'error': 'day, period, and teacher_id are required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Validate
        detector = TimetableConflictDetector(timetable_id=timetable_id)
        validation_result = detector.validate_cell_update(
            cell_id=cell_id,
            teacher_id=teacher_id,
            subject_id=subject_id,
            room_id=room_id,
            day=day,
            period=period
        )
        
        return Response(validation_result, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['PATCH'])
@permission_classes([IsAuthenticated])
def update_timetable_cell(request, timetable_id, cell_id):
    """
    Update a single timetable cell.
    
    Request Body:
        {
            "teacher_id": int (optional),
            "subject_id": int (optional),
            "room_id": int (optional)
        }
    
    Returns:
        {
            "success": bool,
            "cell": {updated cell data},
            "conflicts": [list of conflicts if any]
        }
    """
    try:
        timetable = get_object_or_404(Timetable, id=timetable_id)
        cell = get_object_or_404(TimetableCell, id=cell_id, timetable=timetable)
        
        # Verify user owns this timetable
        if timetable.owner != request.user and not request.user.is_staff:
            return Response(
                {'error': 'You do not have permission to edit this timetable'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Get update data
        teacher_id = request.data.get('teacher_id')
        subject_id = request.data.get('subject_id')
        room_id = request.data.get('room_id')
        
        # Validate the update first
        detector = TimetableConflictDetector(timetable_id=timetable_id)
        validation = detector.validate_cell_update(
            cell_id=cell.id,
            teacher_id=teacher_id if teacher_id else cell.faculty_id,
            subject_id=subject_id if subject_id else cell.subject_id,
            room_id=room_id if room_id else cell.room_id,
            day=cell.day,
            period=cell.period
        )
        
        # If there are critical conflicts, don't save
        if not validation['valid']:
            return Response({
                'success': False,
                'conflicts': validation['conflicts'],
                'warnings': validation['warnings']
            }, status=status.HTTP_409_CONFLICT)
        
        # Update the cell
        with transaction.atomic():
            if teacher_id:
                teacher = get_object_or_404(Faculty, id=teacher_id)
                cell.faculty = teacher
                cell.faculty_name = teacher.name
            
            if subject_id:
                subject = get_object_or_404(Subject, id=subject_id)
                cell.subject = subject
                cell.subject_name = subject.name
            
            if room_id:
                room = get_object_or_404(Room, id=room_id)
                cell.room = room
            
            cell.save()
        
        # Serialize and return
        serializer = TimetableCellSerializer(cell)
        
        return Response({
            'success': True,
            'cell': serializer.data,
            'conflicts': [],
            'warnings': validation['warnings']
        }, status=status.HTTP_200_OK)
        
    except Faculty.DoesNotExist:
        return Response({'error': 'Teacher not found'}, status=status.HTTP_404_NOT_FOUND)
    except Subject.DoesNotExist:
        return Response({'error': 'Subject not found'}, status=status.HTTP_404_NOT_FOUND)
    except Room.DoesNotExist:
        return Response({'error': 'Room not found'}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_teacher_schedule(request, timetable_id, teacher_id):
    """
    Get the full schedule for a specific teacher.
    
    Returns:
        {
            "teacher": {teacher info},
            "schedule": {day -> period -> [classes]}
        }
    """
    try:
        timetable = get_object_or_404(Timetable, id=timetable_id)
        teacher = get_object_or_404(Faculty, id=teacher_id)
        
        # Get schedule
        checker = AvailabilityChecker(timetable_id=timetable_id)
        schedule = checker.get_teacher_schedule(teacher_id)
        
        return Response({
            'teacher': {
                'id': teacher.id,
                'name': teacher.name,
                'email': teacher.email,
                'rank': teacher.rank
            },
            'schedule': schedule
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
