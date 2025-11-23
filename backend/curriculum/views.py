from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from .models import Curriculum
from .serializers import CurriculumSerializer


class CurriculumViewSet(viewsets.ModelViewSet):
    """ViewSet for Curriculum CRUD operations"""
    queryset = Curriculum.objects.all()
    serializer_class = CurriculumSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        queryset = Curriculum.objects.all()
        course_id = self.request.query_params.get('course_id')
        year = self.request.query_params.get('year')
        
        if course_id:
            queryset = queryset.filter(course_id=course_id)
        if year:
            queryset = queryset.filter(year=year)
        
        return queryset
    
    def create(self, request):
        """Create curriculum entry (university admin or HoD)"""
        if request.user.role not in ['super_admin', 'university_admin', 'hod']:
            return Response(
                {'detail': 'You do not have permission to perform this action.'},
                status=status.HTTP_403_FORBIDDEN
            )
        return super().create(request)
    
    def update(self, request, *args, **kwargs):
        """Update curriculum entry (university admin or HoD)"""
        if request.user.role not in ['super_admin', 'university_admin', 'hod']:
            return Response(
                {'detail': 'You do not have permission to perform this action.'},
                status=status.HTTP_403_FORBIDDEN
            )
        return super().update(request, *args, **kwargs)
    
    def destroy(self, request, *args, **kwargs):
        """Delete curriculum entry (university admin or HoD)"""
        if request.user.role not in ['super_admin', 'university_admin', 'hod']:
            return Response(
                {'detail': 'You do not have permission to perform this action.'},
                status=status.HTTP_403_FORBIDDEN
            )
        return super().destroy(request, *args, **kwargs)

