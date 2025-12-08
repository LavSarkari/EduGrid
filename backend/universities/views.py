from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Q
from .models import University, Course, Department
from .serializers import UniversitySerializer, CourseSerializer, DepartmentSerializer
from accounts.models import User


class UniversityViewSet(viewsets.ModelViewSet):
    """ViewSet for University CRUD operations"""
    queryset = University.objects.all()
    serializer_class = UniversitySerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        # Super admin sees all, university admin sees only their university
        if self.request.user.role == 'super_admin':
            return University.objects.all()
        elif self.request.user.role == 'university_admin':
            return University.objects.filter(id=self.request.user.university_id)
        return University.objects.none()
    
    def create(self, request):
        """Create university (super admin only)"""
        if request.user.role != 'super_admin':
            return Response(
                {'detail': 'You do not have permission to perform this action.'},
                status=status.HTTP_403_FORBIDDEN
            )
        return super().create(request)
    
    def update(self, request, *args, **kwargs):
        """Update university (super admin or university admin)"""
        if request.user.role not in ['super_admin', 'university_admin']:
            return Response(
                {'detail': 'You do not have permission to perform this action.'},
                status=status.HTTP_403_FORBIDDEN
            )
        return super().update(request, *args, **kwargs)
    
    @action(detail=False, methods=['post'])
    def register(self, request):
        """
        Unified registration for University and its Admin.
        Restricted to Super Admin only.
        """
        if request.user.role != 'super_admin':
            return Response(
                {'detail': 'You do not have permission to perform this action.'},
                status=status.HTTP_403_FORBIDDEN
            )
            
        from .serializers import UniversityRegistrationSerializer
        
        serializer = UniversityRegistrationSerializer(data=request.data)
        if serializer.is_valid():
            data = serializer.validated_data
            
            try:
                from django.db import transaction
                with transaction.atomic():
                    # 1. Create Admin User
                    user = User.objects.create_user(
                        username=data['admin_email'], # Use email as username
                        email=data['admin_email'],
                        password=data['admin_password'],
                        first_name=data.get('admin_first_name', ''),
                        last_name=data.get('admin_last_name', ''),
                        role='university_admin'
                    )
                    
                    # 2. Create University
                    university = University.objects.create(
                        name=data['name'],
                        code=data['code'],
                        address=data.get('address', ''),
                        contact_email=data.get('contact_email', ''),
                        contact_phone=data.get('contact_phone', ''),
                        admin=user # Link admin immediately
                    )
                    
                    # 3. Link User to University
                    user.university = university
                    user.save()
                    
                    return Response({
                        'detail': 'University and Admin registered successfully.',
                        'university_id': university.id,
                        'admin_email': user.email
                    }, status=status.HTTP_201_CREATED)
            except Exception as e:
                return Response(
                    {'detail': str(e)},
                    status=status.HTTP_400_BAD_REQUEST
                )
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['post'])
    def assign_admin(self, request, pk=None):
        """Assign university admin (super admin only)"""
        if request.user.role != 'super_admin':
            return Response(
                {'detail': 'You do not have permission to perform this action.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        university = self.get_object()
        admin_email = request.data.get('admin_email')
        
        try:
            admin_user = User.objects.get(email=admin_email)
            admin_user.role = 'university_admin'
            admin_user.university_id = university.id
            admin_user.save()
            
            university.admin = admin_user
            university.save()
            
            return Response({'detail': 'University admin assigned successfully'})
        except User.DoesNotExist:
            return Response(
                {'detail': 'User not found'},
                status=status.HTTP_404_NOT_FOUND
            )


class CourseViewSet(viewsets.ModelViewSet):
    """ViewSet for Course CRUD operations"""
    queryset = Course.objects.all()
    serializer_class = CourseSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        university_id = self.request.query_params.get('university_id')
        queryset = Course.objects.all()
        
        if university_id:
            queryset = queryset.filter(university_id=university_id)
        
        # University admin sees only their university's courses
        if self.request.user.role == 'university_admin':
            queryset = queryset.filter(university_id=self.request.user.university_id)
        
        return queryset
    
    @action(detail=False, methods=['get'])
    def search(self, request):
        """Search courses by name or code"""
        query = request.query_params.get('q', '').strip()
        university_id = request.query_params.get('university_id')
        
        if not query:
            return Response([])
        
        queryset = Course.objects.filter(
            Q(name__icontains=query) | Q(code__icontains=query)
        )
        
        if university_id:
            queryset = queryset.filter(university_id=university_id)
        elif request.user.role == 'university_admin':
            queryset = queryset.filter(university_id=request.user.university_id)
        
        queryset = queryset.order_by('name')[:20]  # Limit to 20 results
        
        return Response(CourseSerializer(queryset, many=True).data)
    
    def create(self, request):
        """Create course (super admin or university admin)"""
        if request.user.role not in ['super_admin', 'university_admin']:
            return Response(
                {'detail': 'You do not have permission to perform this action.'},
                status=status.HTTP_403_FORBIDDEN
            )
        return super().create(request)
    
    def update(self, request, *args, **kwargs):
        """Update course (super admin or university admin)"""
        if request.user.role not in ['super_admin', 'university_admin']:
            return Response(
                {'detail': 'You do not have permission to perform this action.'},
                status=status.HTTP_403_FORBIDDEN
            )
        return super().update(request, *args, **kwargs)


class DepartmentViewSet(viewsets.ModelViewSet):
    """ViewSet for Department CRUD operations"""
    queryset = Department.objects.all()
    serializer_class = DepartmentSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        university_id = self.request.query_params.get('university_id')
        queryset = Department.objects.all()
        
        if university_id:
            queryset = queryset.filter(university_id=university_id)
        
        # University admin sees only their university's departments
        if self.request.user.role == 'university_admin':
            queryset = queryset.filter(university_id=self.request.user.university_id)
        # HoD sees only their department
        elif self.request.user.role == 'hod':
            queryset = queryset.filter(hod=self.request.user)
        
        return queryset
    
    def create(self, request):
        """Create department (super admin or university admin)"""
        if request.user.role not in ['super_admin', 'university_admin']:
            return Response(
                {'detail': 'You do not have permission to perform this action.'},
                status=status.HTTP_403_FORBIDDEN
            )
        return super().create(request)
    
    @action(detail=True, methods=['post'])
    def assign_hod(self, request, pk=None):
        """Assign HoD to department (super admin or university admin)"""
        if request.user.role not in ['super_admin', 'university_admin']:
            return Response(
                {'detail': 'You do not have permission to perform this action.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        department = self.get_object()
        hod_email = request.data.get('hod_email')
        
        try:
            hod_user = User.objects.get(email=hod_email)
            hod_user.role = 'hod'
            hod_user.university_id = department.university_id
            hod_user.save()
            
            department.hod = hod_user
            department.save()
            
            return Response({'detail': 'HoD assigned successfully'})
        except User.DoesNotExist:
            return Response(
                {'detail': 'User not found'},
                status=status.HTTP_404_NOT_FOUND
            )

