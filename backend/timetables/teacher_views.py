"""
Teacher-specific API views
Provides endpoints for teachers to view their personalized schedules
"""

from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Q

from faculty.models import Faculty
from .models import Timetable, TimetableCell
from .serializers import TimetableSerializer


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_teacher_schedule(request):
    """
    Get the personal teaching schedule for the logged-in teacher
    Returns all classes assigned to this teacher across all timetables
    """
    try:
        user = request.user
        
        # Check if user is a teacher
        if user.role != 'teacher':
            return Response(
                {'error': 'This endpoint is only for teachers'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Get the faculty record for this user
        try:
            faculty = Faculty.objects.get(user=user)
        except Faculty.DoesNotExist:
            return Response(
                {'error': 'No faculty profile found for this user'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Get all timetable cells where this faculty is assigned
        cells = TimetableCell.objects.filter(
            faculty=faculty
        ).select_related('timetable', 'subject', 'room').order_by('day', 'period')
        
        # Group by timetable
        schedule_by_timetable = {}
        for cell in cells:
            timetable_id = cell.timetable.id
            if timetable_id not in schedule_by_timetable:
                schedule_by_timetable[timetable_id] = {
                    'timetable_id': timetable_id,
                    'timetable_title': cell.timetable.title,
                    'batch_code': cell.timetable.batch.code if cell.timetable.batch else 'N/A',
                    'semester': cell.timetable.config.get('semester', 'N/A'),
                    'classes': []
                }
            
            schedule_by_timetable[timetable_id]['classes'].append({
                'day': cell.day,
                'period': cell.period,
                'subject_name': cell.subject_name or (cell.subject.name if cell.subject else 'N/A'),
                'room_code': cell.room_code or (cell.room.code if cell.room else 'N/A'),
                'is_lab': cell.is_lab,
                'batch_code': cell.timetable.batch.code if cell.timetable.batch else 'N/A'
            })
        
        # Also get teacher-specific timetables (table_type='TEACHER')
        teacher_timetables = Timetable.objects.filter(
            cells__table_type='TEACHER',
            cells__table_ref_id=faculty.id
        ).distinct()
        
        teacher_specific_schedule = []
        for timetable in teacher_timetables:
            teacher_cells = TimetableCell.objects.filter(
                timetable=timetable,
                table_type='TEACHER',
                table_ref_id=faculty.id
            ).order_by('day', 'period')
            
            teacher_specific_schedule.append({
                'timetable_id': timetable.id,
                'timetable_title': timetable.title,
                'semester': timetable.config.get('semester', 'N/A'),
                'classes': [{
                    'day': cell.day,
                    'period': cell.period,
                    'subject_name': cell.subject_name,
                    'room_code': cell.room_code,
                    'is_lab': cell.is_lab,
                    'batch_code': 'From metadata'  # This would come from cell metadata in real implementation
                } for cell in teacher_cells]
            })
        
        return Response({
            'faculty_name': faculty.name,
            'faculty_id': faculty.id,
            'department': faculty.department.name if faculty.department else 'N/A',
            'total_classes': cells.count(),
            'schedule_by_batch': list(schedule_by_timetable.values()),
            'teacher_specific_views': teacher_specific_schedule
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_teacher_weekly_schedule(request):
    """
    Get consolidated weekly schedule for teacher
    Groups all classes by day and period
    """
    try:
        user = request.user
        
        if user.role != 'teacher':
            return Response(
                {'error': 'This endpoint is only for teachers'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        faculty = Faculty.objects.get(user=user)
        
        # Get all cells for this teacher
        cells = TimetableCell.objects.filter(
            faculty=faculty,
            timetable__status='APPROVED'  # Only show approved timetables
        ).select_related('timetable', 'subject', 'room').order_by('day', 'period')
        
        # Build weekly grid
        days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat']
        weekly_schedule = {day: {} for day in days}
        
        for cell in cells:
            if cell.day not in weekly_schedule:
                weekly_schedule[cell.day] = {}
            
            period = cell.period
            if period not in weekly_schedule[cell.day]:
                weekly_schedule[cell.day][period] = []
            
            weekly_schedule[cell.day][period].append({
                'subject': cell.subject_name or (cell.subject.name if cell.subject else 'N/A'),
                'batch': cell.timetable.batch.code if cell.timetable.batch else 'N/A',
                'room': cell.room_code or (cell.room.code if cell.room else 'N/A'),
                'is_lab': cell.is_lab
            })
        
        return Response({
            'faculty_name': faculty.name,
            'weekly_schedule': weekly_schedule
        }, status=status.HTTP_200_OK)
        
    except Faculty.DoesNotExist:
        return Response(
            {'error': 'No faculty profile found'},
            status=status.HTTP_404_NOT_FOUND
        )
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_teacher_workload_stats(request):
    """
    Get workload statistics for teacher
    """
    try:
        user = request.user
        
        if user.role != 'teacher':
            return Response(
                {'error': 'This endpoint is only for teachers'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        faculty = Faculty.objects.get(user=user)
        
        # Get all approved timetable cells for this teacher
        cells = TimetableCell.objects.filter(
            faculty=faculty,
            timetable__status='APPROVED'
        )
        
        total_classes = cells.count()
        lab_classes = cells.filter(is_lab=True).count()
        theory_classes = total_classes - lab_classes
        
        # Count unique subjects
        unique_subjects = cells.values('subject_name').distinct().count()
        
        # Count unique batches
        unique_batches = cells.filter(
            timetable__batch__isnull=False
        ).values('timetable__batch').distinct().count()
        
        # Classes per day
        classes_per_day = {}
        for day in ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat']:
            classes_per_day[day] = cells.filter(day=day).count()
        
        return Response({
            'faculty_name': faculty.name,
            'total_classes_per_week': total_classes,
            'lab_classes': lab_classes,
            'theory_classes': theory_classes,
            'unique_subjects': unique_subjects,
            'unique_batches': unique_batches,
            'classes_per_day': classes_per_day,
            'average_per_day': round(total_classes / 6, 1) if total_classes > 0 else 0
        }, status=status.HTTP_200_OK)
        
    except Faculty.DoesNotExist:
        return Response(
            {'error': 'No faculty profile found'},
            status=status.HTTP_404_NOT_FOUND
        )
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
