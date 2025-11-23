"""
Timetable Views with Multi-Alternative Generation Support
"""
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from batches.models import Batch
from .enhanced_generator import EnhancedTimetableGenerator
from .conflict_detector import validate_before_generation
from .serializers import TimetableSerializer, TimetableCellSerializer
from .models import Timetable


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def check_generation_conflicts(request):
    """
    Check for conflicts before generating timetable
    Implements 40% threshold rule
    """
    try:
        batch_id = request.data.get('batch_id')
        semester = request.data.get('semester')
        config = request.data.get('config', {})
        
        if not batch_id or not semester:
            return Response(
                {'error': 'batch_id and semester are required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            batch = Batch.objects.get(id=batch_id)
        except Batch.DoesNotExist:
            return Response(
                {'error': 'Batch not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Run validation
        validation_report = validate_before_generation(batch, semester, config)
        
        return Response(validation_report, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def generate_multiple_timetables(request):
    """
    Generate multiple timetable alternatives for comparison
    
    Request body:
    {
        "batch_id": 123,
        "semester": 1,
        "num_alternatives": 4,  // Optional, default 4
        "special_classes": [     // Optional, priority classes
            {
                "subject_id": 456,
                "faculty_id": 789,
                "room_id": 101,
                "day": "Mon",
                "period": 2
            }
        ],
        "config": {              // Optional configuration
            "break_periods": [3],
            "max_iterations": 1000
        }
    }
    
    Response:
    {
        "alternatives": [
            {
                "timetable_id": 1,
                "alternative_number": 1,
                "title": "...",
                "quality_score": 85.5,
                "conflict_count": 2,
                "workload_balance": 1.2,
                ...
            },
            ...
        ],
        "comparison_data": {
            "metrics_comparison": {...},
            "recommendations": [...]
        }
    }
    """
    # Validate permissions
    if request.user.role not in ['hod', 'university_admin']:
        return Response(
            {'error': 'Only HOD and University Admin can generate timetables'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    # Get parameters
    batch_id = request.data.get('batch_id')
    semester = request.data.get('semester')
    num_alternatives = request.data.get('num_alternatives', 4)
    special_classes = request.data.get('special_classes', [])
    config = request.data.get('config', {})
    
    # Validate required fields
    if not batch_id or not semester:
        return Response(
            {'error': 'batch_id and semester are required'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Get batch
    try:
        batch = Batch.objects.get(id=batch_id)
    except Batch.DoesNotExist:
        return Response(
            {'error': 'Batch not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    # Check authorization (HOD can only generate for their department)
    if request.user.role == 'hod':
        if batch.department.hod_id != request.user.id:
            return Response(
                {'error': 'You can only generate timetables for your department'},
                status=status.HTTP_403_FORBIDDEN
            )
    
    try:
        # Generate multiple alternatives
        generator = MultiTimetableGenerator(
            batch=batch,
            semester=semester,
            owner=request.user,
            special_classes=special_classes,
            config=config
        )
        
        alternatives = generator.generate_alternatives(num_alternatives)
        
        if not alternatives:
            return Response(
                {'error': 'Could not generate any timetables'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
        
        # Get comparison data
        comparison_data = generator.get_comparison_data()
        
        return Response({
            'success': True,
            'message': f'Generated {len(alternatives)} alternative timetables',
            'alternatives': comparison_data['alternatives'],
            'comparison_data': {
                'metrics_comparison': comparison_data['metrics_comparison'],
                'recommendations': comparison_data['recommendations']
            }
        }, status=status.HTTP_201_CREATED)
    
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def approve_timetable_alternative(request, timetable_id):
    """
    Approve a specific timetable alternative and delete the rest
    
    Path param:
        timetable_id:  ID of the timetable to approve
    
    Request body:
    {
        "alternatives_to_delete": [2, 3, 4]  // IDs of other alternatives
    }
    """
    # Validate permissions
    if request.user.role not in ['hod', 'university_admin']:
        return Response(
            {'error': 'Only HOD and University Admin can approve timetables'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    try:
        timetable = Timetable.objects.get(id=timetable_id)
    except Timetable.DoesNotExist:
        return Response(
            {'error': 'Timetable not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    # Check authorization
    if request.user.role == 'hod':
        if timetable.batch.department.hod_id != request.user.id:
            return Response(
                {'error': 'You can only approve timetables for your department'},
                status=status.HTTP_403_FORBIDDEN
            )
    
    # Approve this timetable
    timetable.is_approved = True
    timetable.is_active = True
    timetable.status = 'APPROVED'
    timetable.save()
    
    # Archive other alternatives for the same batch and semester
    # (Assuming alternatives share the same batch and semester logic, though semester isn't directly on Timetable model yet, 
    # we can infer from the batch or the generation group if we had one. For now, we'll use the list passed from frontend)
    
    alternatives_to_delete = request.data.get('alternatives_to_delete', [])
    if alternatives_to_delete:
        # Instead of deleting, we archive them
        Timetable.objects.filter(id__in=alternatives_to_delete).update(status='ARCHIVED', is_active=False)
    
    return Response({
        'success': True,
        'message': f'Timetable approved and alternatives archived',
        'timetable': TimetableSerializer(timetable).data
    }, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_timetable_analytics(request, timetable_id):
    """
    Get detailed analytics for a specific timetable
    """
    try:
        timetable = Timetable.objects.get(id=timetable_id)
    except Timetable.DoesNotExist:
        return Response(
            {'error': 'Timetable not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    # Calculate analytics
    from .multi_generator import MultiTimetableGenerator
    from conflicts.models import Conflict
    
    conflicts = list(Conflict.objects.filter(timetable=timetable, is_resolved=False))
    
    # Create a minimal generator instance just for analytics
    generator = MultiTimetableGenerator(
        batch=timetable.batch,
        semester=1,  # Dummy value
        owner=request.user
    )
    
    analytics = generator._calculate_analytics(timetable, 1, conflicts)
    
    return Response({
        'timetable_id': timetable.id,
        'analytics': {
            'total_classes': analytics.total_classes,
            'conflict_count': analytics.conflict_count,
            'quality_score': analytics.quality_score,
            'faculty_workload_balance': analytics.faculty_workload_balance,
            'avg_faculty_hours': analytics.avg_faculty_hours,
            'min_faculty_hours': analytics.min_faculty_hours,
            'max_faculty_hours': analytics.max_faculty_hours,
            'faculty_utilization': analytics.faculty_utilization,
            'room_utilization': analytics.room_utilization,
            'room_utilization_percentage': analytics.room_utilization_percentage,
            'constraint_satisfaction_rate': analytics.constraint_satisfaction_rate,
            'avg_gaps_per_day': analytics.avg_gaps_per_day,
            'max_consecutive_classes': analytics.max_consecutive_classes,
            'days_utilized': analytics.days_utilized,
        }
    }, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def list_timetables(request):
    """
    List all timetables for the current user's department/university
    """
    user = request.user
    
    if user.role == 'hod':
        # HOD sees only their department's timetables
        from universities.models import Department
        try:
            department = Department.objects.get(hod=user)
            timetables = Timetable.objects.filter(
                batch__department=department
            ).select_related('batch', 'owner')
        except Department.DoesNotExist:
            timetables = []
    
    elif user.role == 'university_admin':
        # Admin sees all timetables in their university
        timetables = Timetable.objects.filter(
            batch__department__university=user.university
        ).select_related('batch', 'owner')
    
    else:
        # Teachers see only approved timetables
        timetables = Timetable.objects.filter(
            is_approved=True,
            is_active=True
        ).select_related('batch', 'owner')
    
    serializer = TimetableSerializer(timetables, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_timetable_details(request, timetable_id):
    """
    Get detailed timetable with all cells
    """
    try:
        timetable = Timetable.objects.get(id=timetable_id)
    except Timetable.DoesNotExist:
        return Response(
            {'error': 'Timetable not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    # Get cells
    cells = timetable.cells.all().select_related('subject', 'faculty', 'room')
    
    return Response({
        'timetable': TimetableSerializer(timetable).data,
        'cells': TimetableCellSerializer(cells, many=True).data
    }, status=status.HTTP_200_OK)
