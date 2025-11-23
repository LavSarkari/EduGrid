from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from django.db.models import Q
from .models import Room
from .serializers import RoomSerializer
from universities.models import Department


class RoomViewSet(viewsets.ModelViewSet):
    """ViewSet for Room CRUD operations"""
    queryset = Room.objects.all()
    serializer_class = RoomSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        """Filter rooms based on user role"""
        queryset = Room.objects.all()
        
        # HoD sees their department's rooms and shared rooms
        if self.request.user.role == 'hod':
            try:
                department = Department.objects.get(hod=self.request.user)
                queryset = queryset.filter(
                    Q(department_id=department.id) | 
                    Q(university_id=department.university_id, department__isnull=True)
                )
            except Department.DoesNotExist:
                queryset = queryset.none()
        
        # University admin sees only their university's rooms
        elif self.request.user.role == 'university_admin':
            queryset = queryset.filter(university_id=self.request.user.university_id)
        
        return queryset
    
    def create(self, request):
        """Create new room (admin or HoD)"""
        if request.user.role not in ['admin', 'hod', 'university_admin']:
            return Response(
                {'detail': 'You do not have permission to perform this action.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # HoD can only create rooms for their department
        if request.user.role == 'hod':
            try:
                department = Department.objects.get(hod=request.user)
                request.data['department_id'] = department.id
                request.data['university_id'] = department.university_id
            except Department.DoesNotExist:
                return Response(
                    {'detail': 'Department not found for this HoD'},
                    status=status.HTTP_404_NOT_FOUND
                )
        
        return super().create(request)
    
    def update(self, request, *args, **kwargs):
        """Update room (admin or HoD for their department)"""
        room = self.get_object()
        
        if request.user.role == 'hod':
            try:
                department = Department.objects.get(hod=request.user)
                # HoD can update their department's rooms or shared rooms
                if room.department_id != department.id and room.department is not None:
                    return Response(
                        {'detail': 'You can only update rooms in your department or shared rooms.'},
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
        """Partial update room (admin or HoD for their department)"""
        room = self.get_object()
        
        if request.user.role == 'hod':
            try:
                department = Department.objects.get(hod=request.user)
                if room.department_id != department.id and room.department is not None:
                    return Response(
                        {'detail': 'You can only update rooms in your department or shared rooms.'},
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
        """Delete room (admin or HoD for their department)"""
        room = self.get_object()
        
        if request.user.role == 'hod':
            try:
                department = Department.objects.get(hod=request.user)
                if room.department_id != department.id:
                    return Response(
                        {'detail': 'You can only delete rooms in your department.'},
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

