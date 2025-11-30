from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Q
from .models import Subject
from .serializers import SubjectSerializer
from universities.models import Department


class SubjectViewSet(viewsets.ModelViewSet):
    """ViewSet for Subject CRUD operations"""
    queryset = Subject.objects.all()
    serializer_class = SubjectSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        """Allow filtering by search query and restrict HODs to their department subjects"""
        queryset = super().get_queryset()
        
        # Filter by search query
        search = self.request.query_params.get('search', None)
        if search:
            queryset = queryset.filter(
                Q(name__icontains=search) | Q(code__icontains=search)
            )
            
        # Restrict HODs to their department subjects
        if self.request.user.role == 'hod':
            try:
                department = Department.objects.get(hod=self.request.user)
                
                # STRICT ISOLATION LOGIC:
                # 1. Subjects explicitly owned by my department
                filters = Q(department=department)
                
                # 2. Shared subjects (department=None) that are in my curriculum
                if department.course:
                    curriculum_filter = Q(department__isnull=True) & (
                        Q(curriculum_entries__course=department.course) |
                        Q(elective_options__elective_group__course=department.course)
                    )
                    filters |= curriculum_filter
                
                queryset = queryset.filter(filters).distinct()
            except Department.DoesNotExist:
                queryset = queryset.none()
                
        return queryset
    
    @action(detail=False, methods=['get'])
    def search(self, request):
        """Search subjects by name or code"""
        query = request.query_params.get('q', '').strip()
        if not query:
            return Response([])
        
        # Use get_queryset to ensure filtering rules apply
        subjects = self.get_queryset().filter(
            Q(name__icontains=query) | Q(code__icontains=query)
        ).order_by('name')[:20]  # Limit to 20 results
        
        return Response(SubjectSerializer(subjects, many=True).data)
    
    def perform_create(self, serializer):
        """Auto-assign department for HoDs"""
        if self.request.user.role == 'hod':
            try:
                department = Department.objects.get(hod=self.request.user)
                serializer.save(department=department, university=department.university)
            except Department.DoesNotExist:
                # Fallback (should not happen for valid HoD)
                serializer.save()
        else:
            serializer.save()

    def create(self, request, *args, **kwargs):
        """Create new subject (admin, HoD, or university admin)"""
        if request.user.role not in ['admin', 'hod', 'university_admin']:
            return Response(
                {'detail': 'You do not have permission to perform this action.'},
                status=status.HTTP_403_FORBIDDEN
            )
        return super().create(request, *args, **kwargs)
    
    def update(self, request, *args, **kwargs):
        """Update subject (admin, HoD, or university admin)"""
        if request.user.role not in ['admin', 'hod', 'university_admin']:
            return Response(
                {'detail': 'You do not have permission to perform this action.'},
                status=status.HTTP_403_FORBIDDEN
            )
        return super().update(request, *args, **kwargs)
    
    def partial_update(self, request, *args, **kwargs):
        """Partial update subject (admin, HoD, or university admin)"""
        if request.user.role not in ['admin', 'hod', 'university_admin']:
            return Response(
                {'detail': 'You do not have permission to perform this action.'},
                status=status.HTTP_403_FORBIDDEN
            )
        return super().partial_update(request, *args, **kwargs)
    
    def destroy(self, request, *args, **kwargs):
        """Delete subject (admin, HoD, or university admin)"""
        if request.user.role not in ['admin', 'hod', 'university_admin']:
            return Response(
                {'detail': 'You do not have permission to perform this action.'},
                status=status.HTTP_403_FORBIDDEN
            )
        return super().destroy(request, *args, **kwargs)

