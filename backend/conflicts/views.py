from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Q
from .models import Conflict
from .serializers import ConflictSerializer, ConflictResolveSerializer


class ConflictViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for Conflict operations"""
    queryset = Conflict.objects.all()
    serializer_class = ConflictSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        """Filter conflicts based on user role"""
        queryset = Conflict.objects.all()
        
        # HoD sees only conflicts for their department's timetables
        if self.request.user.role == 'hod':
            from universities.models import Department
            try:
                department = Department.objects.get(hod=self.request.user)
                # Get batches for this department
                from batches.models import Batch
                department_batches = Batch.objects.filter(department_id=department.id)
                batch_ids = department_batches.values_list('id', flat=True)
                # Get timetables for these batches
                from timetables.models import Timetable
                department_timetables = Timetable.objects.filter(batch_id__in=batch_ids)
                timetable_ids = department_timetables.values_list('id', flat=True)
                queryset = queryset.filter(timetable_id__in=timetable_ids)
            except Department.DoesNotExist:
                queryset = queryset.none()
        
        timetable_id = self.request.query_params.get('timetable_id', None)
        is_resolved = self.request.query_params.get('is_resolved', None)
        
        if timetable_id:
            queryset = queryset.filter(timetable_id=timetable_id)
        
        if is_resolved is not None:
            is_resolved_bool = is_resolved.lower() == 'true'
            queryset = queryset.filter(is_resolved=is_resolved_bool)
        
        return queryset
    
    @action(detail=True, methods=['post'])
    def resolve(self, request, pk=None):
        """Resolve a conflict (admin or HoD)"""
        if request.user.role not in ['admin', 'hod', 'university_admin']:
            return Response(
                {'detail': 'You do not have permission to perform this action.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        serializer = ConflictResolveSerializer(data=request.data)
        if serializer.is_valid():
            conflict = self.get_object()
            conflict.is_resolved = True
            conflict.save()
            return Response(ConflictSerializer(conflict).data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

