from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from .models import Batch
from .serializers import BatchSerializer
from universities.models import Department


class BatchViewSet(viewsets.ModelViewSet):
    """ViewSet for Batch CRUD operations"""
    queryset = Batch.objects.all()
    serializer_class = BatchSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        """Filter batches based on user role"""
        queryset = Batch.objects.all()
        
        # HoD sees only their department's batches
        if self.request.user.role == 'hod':
            try:
                department = Department.objects.get(hod=self.request.user)
                queryset = queryset.filter(department_id=department.id)
            except Department.DoesNotExist:
                queryset = queryset.none()
        
        # University admin sees only their university's batches
        elif self.request.user.role == 'university_admin':
            queryset = queryset.filter(university_id=self.request.user.university_id)
        
        return queryset
    
    def create(self, request):
        """Create new batch (admin or HoD)"""
        if request.user.role not in ['admin', 'hod', 'university_admin']:
            return Response(
                {'detail': 'You do not have permission to perform this action.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # HoD can only create batches for their department
        if request.user.role == 'hod':
            try:
                department = Department.objects.get(hod=request.user)
                request.data['department_id'] = department.id
            except Department.DoesNotExist:
                return Response(
                    {'detail': 'Department not found for this HoD'},
                    status=status.HTTP_404_NOT_FOUND
                )
        
        return super().create(request)
    
    def update(self, request, *args, **kwargs):
        """Update batch (admin or HoD for their department)"""
        batch = self.get_object()
        
        if request.user.role == 'hod':
            try:
                department = Department.objects.get(hod=request.user)
                if batch.department_id != department.id:
                    return Response(
                        {'detail': 'You can only update batches in your department.'},
                        status=status.HTTP_403_FORBIDDEN
                    )
            except Department.DoesNotExist:
                return Response(
                    {'detail': 'Department not found'},
                    status=status.HTTP_404_NOT_FOUND
                )
        elif request.user.role not in ['admin', 'university_admin']:
            return Response(
                {'detail': 'You do not have permission to perform this action.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        return super().update(request, *args, **kwargs)
    
    def partial_update(self, request, *args, **kwargs):
        """Partial update batch (admin or HoD for their department)"""
        batch = self.get_object()
        
        if request.user.role == 'hod':
            try:
                department = Department.objects.get(hod=request.user)
                if batch.department_id != department.id:
                    return Response(
                        {'detail': 'You can only update batches in your department.'},
                        status=status.HTTP_403_FORBIDDEN
                    )
            except Department.DoesNotExist:
                return Response(
                    {'detail': 'Department not found'},
                    status=status.HTTP_404_NOT_FOUND
                )
        elif request.user.role not in ['admin', 'university_admin']:
            return Response(
                {'detail': 'You do not have permission to perform this action.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        return super().partial_update(request, *args, **kwargs)
    
    def destroy(self, request, *args, **kwargs):
        """Delete batch (admin or HoD for their department)"""
        batch = self.get_object()
        
        if request.user.role == 'hod':
            try:
                department = Department.objects.get(hod=request.user)
                if batch.department_id != department.id:
                    return Response(
                        {'detail': 'You can only delete batches in your department.'},
                        status=status.HTTP_403_FORBIDDEN
                    )
            except Department.DoesNotExist:
                return Response(
                    {'detail': 'Department not found'},
                    status=status.HTTP_404_NOT_FOUND
                )
        elif request.user.role not in ['admin', 'university_admin']:
            return Response(
                {'detail': 'You do not have permission to perform this action.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        return super().destroy(request, *args, **kwargs)

