"""
Timetable Views with Multi-Alternative Generation Support
"""
from rest_framework import status
from datetime import datetime
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from batches.models import Batch
from .enhanced_generator import EnhancedTimetableGenerator
from .multi_generator import MultiTimetableGenerator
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
    print(f"DEBUG: approve_timetable_alternative called for {timetable_id} by {request.user}")
    """
    Approve a specific timetable alternative and DELETE all other drafts
    
    Path param:
        timetable_id:  ID of the timetable to approve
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
    
    # DELETE all other DRAFT timetables for same batch and semester
    deleted_count, _ = Timetable.objects.filter(
        batch=timetable.batch,
        semester=timetable.semester,
        status='DRAFT'
    ).exclude(id=timetable_id).delete()
    
    return Response({
        'success': True,
        'message': f'Timetable approved and {deleted_count} alternative(s) deleted',
        'deleted_count': deleted_count,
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
    from .services.analytics_service import AnalyticsService
    
    analytics_data = AnalyticsService.get_analytics(timetable_id)
    
    return Response({
        'timetable_id': timetable.id,
        'analytics': analytics_data
    }, status=status.HTTP_200_OK)



@api_view(['GET'])
@permission_classes([IsAuthenticated])
def list_timetables(request):
    """
    List all timetables for the current user's department/university
    """
    user = request.user
    
    status_param = request.query_params.get('status')
    
    if user.role == 'hod':
        # HOD sees only their department's timetables
        from universities.models import Department
        try:
            department = Department.objects.get(hod=user)
            filters = {'batch__department': department}
            if status_param:
                filters['status'] = status_param
            else:
                # Default behavior: Show APPROVED if no status specified? 
                # Or show all? Let's default to APPROVED to match previous behavior
                filters['status'] = 'APPROVED'
                
            timetables = Timetable.objects.filter(**filters).select_related('batch', 'owner')
        except Department.DoesNotExist:
            timetables = []
    
    elif user.role == 'university_admin':
        # Admin sees all timetables in their university
        filters = {'batch__department__university': user.university}
        if status_param:
            filters['status'] = status_param
        else:
            filters['status'] = 'APPROVED'
            
        timetables = Timetable.objects.filter(**filters).select_related('batch', 'owner')
    
    else:
        # Teachers see only approved timetables
        timetables = Timetable.objects.filter(
            is_approved=True,
            is_active=True
        ).select_related('batch', 'owner')
    
    serializer = TimetableSerializer(timetables, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(['GET', 'DELETE', 'PATCH', 'PUT'])
@permission_classes([IsAuthenticated])
def get_timetable_details(request, timetable_id):
    """
    Get detailed timetable with all cells or delete timetable
    """
    try:
        timetable = Timetable.objects.get(id=timetable_id)
    except Timetable.DoesNotExist:
        return Response(
            {'error': 'Timetable not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    # DELETE method
    if request.method == 'DELETE':
        # Check permissions
        if request.user.role not in ['hod', 'university_admin']:
            return Response(
                {'error': 'Only HOD and University Admin can delete timetables'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Check authorization for HOD
        if request.user.role == 'hod':
            if timetable.batch.department.hod_id != request.user.id:
                return Response(
                    {'error': 'You can only delete timetables for your department'},
                    status=status.HTTP_403_FORBIDDEN
                )
        
        timetable.delete()
        return Response({
            'success': True,
            'message': 'Timetable deleted successfully'
        }, status=status.HTTP_200_OK)
    
    # PATCH/PUT method
    elif request.method in ['PATCH', 'PUT']:
        # Check permissions - strictly same as DELETE for now
        if request.user.role not in ['hod', 'university_admin']:
            return Response(
                {'error': 'Only HOD and University Admin can update timetables'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Check authorization for HOD
        if request.user.role == 'hod':
            if timetable.batch and timetable.batch.department.hod_id != request.user.id:
                return Response(
                    {'error': 'You can only update timetables for your department'},
                    status=status.HTTP_403_FORBIDDEN
                )

        serializer = TimetableSerializer(timetable, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            # Return full details just like GET to keep frontend in sync
            cells = timetable.cells.all().select_related('subject', 'faculty', 'room')
            return Response({
                'timetable': serializer.data,
                'cells': TimetableCellSerializer(cells, many=True).data
            }, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    # GET method
    cells = timetable.cells.all().select_related('subject', 'faculty', 'room')
    
    return Response({
        'timetable': TimetableSerializer(timetable).data,
        'cells': TimetableCellSerializer(cells, many=True).data
    }, status=status.HTTP_200_OK)


@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def delete_timetable(request, timetable_id):
    """Delete a specific timetable"""
    try:
        timetable = Timetable.objects.get(id=timetable_id)
        
        # Check permissions
        if request.user.role not in ['hod', 'university_admin']:
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
            
        if request.user.role == 'hod':
            if timetable.batch.department.hod_id != request.user.id:
                return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        timetable.delete()
        return Response({'message': 'Timetable deleted successfully'}, status=status.HTTP_200_OK)
    except Timetable.DoesNotExist:
        return Response({'error': 'Timetable not found'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def flush_all_timetables(request):
    """
    Delete ALL timetables created by the current user (HOD)
    """
    try:
        # Delete all timetables owned by user
        count, _ = Timetable.objects.filter(owner=request.user).delete()
        
        return Response({
            'message': f'Successfully deleted {count} timetables',
            'deleted_count': count
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_timetable_cells(request, timetable_id):
    """
    Get just the cells for a timetable (for modal display)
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
    
    return Response(TimetableCellSerializer(cells, many=True).data, status=status.HTTP_200_OK)


# ========== PRIORITY QUEUE GENERATION ENDPOINTS ==========

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def generate_with_priority_queue(request):
    """Generate timetable using V2 algorithm"""
    try:
        from .priority_queue_generator import PriorityQueueGenerator
        from .priority_serializers import PriorityQueueConfigSerializer
        from .serializers import TimetableSerializer
        
        config_serializer = PriorityQueueConfigSerializer(data=request.data)
        if not config_serializer.is_valid():
            return Response(config_serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        data = config_serializer.validated_data
        
        # Initialize Generator
        generator = PriorityQueueGenerator(
            config=data,
            owner=request.user
        )
        
        # Generate Candidates (Top 3)
        candidates = generator.generate(num_candidates=3)
        
        if not candidates:
            return Response({
                'success': False,
                'error': 'Failed to generate any valid candidates'
            }, status=status.HTTP_400_BAD_REQUEST)
            
        results = []
        for i, candidate in enumerate(candidates):
            # Generate suggestions
            suggestions = generator.generate_suggestions(candidate)
            
            # Save to DB
            # We append the option number to the title to distinguish them
            created_timetables = generator.save_candidate(candidate, request.user)
            for t in created_timetables:
                t.title = f"{t.title} (Option {i+1})"
                t.save()
                
            results.append({
                'option': i + 1,
                'score': candidate['score'],
                'timetables': TimetableSerializer(created_timetables, many=True).data,
                'suggestions': suggestions
            })
        
        return Response({
            'success': True,
            'message': f"Generated {len(results)} options",
            'candidates': results
        }, status=status.HTTP_201_CREATED)
                
    except Exception as e:
        import traceback
        print(f"Error in generate_with_priority_queue: {str(e)}")
        traceback.print_exc()
        return Response({
            'success': False,
            'error': 'Internal Server Error',
            'detail': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def check_generation_feasibility(request):
    """Check if generation is feasible before attempting"""
    from .priority_queue_generator import PriorityQueueGenerator
    from .priority_serializers import PriorityQueueConfigSerializer
    
    config_serializer = PriorityQueueConfigSerializer(data=request.data)
    if not config_serializer.is_valid():
        return Response(config_serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    generator = PriorityQueueGenerator(config_serializer.validated_data, request.user)
    generator._load_data()
    
    if not generator.pre_validate():
        return Response({
            'feasible': False,
            'conflicts': generator.pre_validation_errors
        }, status=status.HTTP_200_OK)
    
    return Response({'feasible': True}, status=status.HTTP_200_OK)


@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def manage_special_classes(request):
    """Manage special class assignments"""
    from .models import SpecialClass
    from .priority_serializers import SpecialClassSerializer
    
    if request.method == 'GET':
        if request.user.role == 'hod':
            from universities.models import Department
            try:
                department = Department.objects.get(hod=request.user)
                special_classes = SpecialClass.objects.filter(
                    batch__department=department, is_active=True
                ).select_related('batch', 'subject', 'teacher', 'room')
            except Department.DoesNotExist:
                special_classes = []
        else:
            special_classes = SpecialClass.objects.filter(is_active=True)
        
        serializer = SpecialClassSerializer(special_classes, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
    
    elif request.method == 'POST':
        serializer = SpecialClassSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(created_by=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET', 'PUT', 'DELETE'])
@permission_classes([IsAuthenticated])
def special_class_detail(request, special_class_id):
    """Get, update, or delete a special class"""
    from .models import SpecialClass
    from .priority_serializers import SpecialClassSerializer
    
    try:
        special_class = SpecialClass.objects.get(id=special_class_id)
    except SpecialClass.DoesNotExist:
        return Response({'error': 'Special class not found'}, status=status.HTTP_404_NOT_FOUND)
    
    if request.method == 'GET':
        serializer = SpecialClassSerializer(special_class)
        return Response(serializer.data, status=status.HTTP_200_OK)
    elif request.method == 'PUT':
        serializer = SpecialClassSerializer(special_class, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    elif request.method == 'DELETE':
        special_class.is_active = False
        special_class.save()
        return Response({'message': 'Special class deleted'}, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_constraint_report(request, timetable_id):
    """Get constraint report for a timetable"""
    from .models import GenerationConstraintReport
    from .priority_serializers import GenerationConstraintReportSerializer
    
    try:
        report = GenerationConstraintReport.objects.get(timetable_id=timetable_id)
        serializer = GenerationConstraintReportSerializer(report)
        return Response(serializer.data, status=status.HTTP_200_OK)
    except GenerationConstraintReport.DoesNotExist:
        return Response({'error': 'Constraint report not found'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def export_my_schedule(request):
    """
    Export the current user's (teacher's) consolidated schedule as PDF
    """
    if request.user.role != 'teacher':
        return Response({'error': 'Only teachers can export their schedule'}, status=status.HTTP_403_FORBIDDEN)

    try:
        from .services.export_service import TimetableExportService
        
        # 1. Get all approved timetables
        timetables = Timetable.objects.filter(
            is_approved=True,
            is_active=True
        ).select_related('batch', 'batch__department')
        
        if not timetables.exists():
            return Response({'error': 'No approved timetables found'}, status=status.HTTP_404_NOT_FOUND)

        # 2. Generate teacher schedules using the service
        # This returns a dict: { 'Teacher Name': { ...data... } }
        teacher_schedules = TimetableExportService._generate_teacher_schedules(timetables)
        
        # 3. Find the current user's schedule
        # We need to match by name. The service uses faculty.name.
        # Ideally we should match by ID, but the service is built around names for bulk export.
        # Let's try to find a match.
        user_full_name = request.user.full_name
        
        # Fallback: if full_name doesn't match, try to find by email if possible, 
        # but the service keys are names.
        # Let's assume full_name matches for now.
        
        my_schedule_data = teacher_schedules.get(user_full_name)
        
        if not my_schedule_data:
            # Try partial match or case insensitive
            for name, data in teacher_schedules.items():
                if name.lower() == user_full_name.lower():
                    my_schedule_data = data
                    break
        
        if not my_schedule_data:
             return Response({'error': f'No schedule data found for {user_full_name}'}, status=status.HTTP_404_NOT_FOUND)

        # 4. Generate PDF
        pdf_content = TimetableExportService.generate_pdf(my_schedule_data)
        
        # 5. Return response
        from django.http import HttpResponse
        response = HttpResponse(pdf_content, content_type='application/pdf')
        filename = f"My_Schedule_{datetime.now().strftime('%Y%m%d')}.pdf"
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        return response

    except Exception as e:
        import traceback
        traceback.print_exc()
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

