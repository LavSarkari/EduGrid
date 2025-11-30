from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Q
from .models import Faculty, FacultyAvailability, FacultyWorkloadConstraints
from .serializers import FacultySerializer, FacultyAvailabilitySerializer, FacultyWorkloadConstraintsSerializer
from universities.models import Department


class FacultyViewSet(viewsets.ModelViewSet):
    """ViewSet for Faculty CRUD operations"""
    queryset = Faculty.objects.all()
    serializer_class = FacultySerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        """Filter faculty based on user role"""
        queryset = Faculty.objects.all()
        
        # HoD sees only their department's faculty
        if self.request.user.role == 'hod':
            try:
                department = Department.objects.get(hod=self.request.user)
                queryset = queryset.filter(department=department)
            except Department.DoesNotExist:
                queryset = queryset.none()
        
        # University admin sees only their university's faculty
        elif self.request.user.role == 'university_admin':
            # Filter by department's university
            queryset = queryset.filter(department__university=self.request.user.university)
        
        return queryset
    
    def list(self, request):
        """List all faculty"""
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    
    def create(self, request):
        """Create new faculty (admin or HoD)"""
        if request.user.role not in ['super_admin', 'university_admin', 'hod']:
            return Response(
                {'detail': 'You do not have permission to perform this action.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        data = request.data.copy()
        
        # Email is required
        if not data.get('email') or not data.get('email').strip():
            return Response(
                {'detail': 'Email is required for faculty members'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Normalize email
        data['email'] = data.get('email').strip().lower()
        
        # HoD can only create faculty for their department
        if request.user.role == 'hod':
            try:
                department = Department.objects.get(hod=request.user)
                data['department'] = department.id  # Serializer will handle ForeignKey conversion
            except Department.DoesNotExist:
                return Response(
                    {'detail': 'Department not found for this HoD'},
                    status=status.HTTP_404_NOT_FOUND
                )
        
        serializer = self.get_serializer(data=data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        headers = self.get_success_headers(serializer.data)
        return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)
    
    def update(self, request, *args, **kwargs):
        """Update faculty (admin or HoD for their department)"""
        faculty = self.get_object()
        
        # Email validation for updates
        if 'email' in request.data:
            email = request.data.get('email', '').strip().lower()
            if not email:
                return Response(
                    {'detail': 'Email is required'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            request.data['email'] = email
        
        if request.user.role == 'hod':
            try:
                department = Department.objects.get(hod=request.user)
                if faculty.department != department:
                    return Response(
                        {'detail': 'You can only update faculty in your department.'},
                        status=status.HTTP_403_FORBIDDEN
                    )
            except Department.DoesNotExist:
                return Response(
                    {'detail': 'Department not found'},
                    status=status.HTTP_404_NOT_FOUND
                )
        elif request.user.role not in ['super_admin', 'university_admin']:
            return Response(
                {'detail': 'You do not have permission to perform this action.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        return super().update(request, *args, **kwargs)
    
    def partial_update(self, request, *args, **kwargs):
        """Partial update faculty (admin or HoD for their department)"""
        faculty = self.get_object()
        
        # Email validation for updates
        if 'email' in request.data:
            email = request.data.get('email', '').strip().lower()
            if not email:
                return Response(
                    {'detail': 'Email is required'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            request.data['email'] = email
        
        if request.user.role == 'hod':
            try:
                department = Department.objects.get(hod=request.user)
                if faculty.department != department:
                    return Response(
                        {'detail': 'You can only update faculty in your department.'},
                        status=status.HTTP_403_FORBIDDEN
                    )
            except Department.DoesNotExist:
                return Response(
                    {'detail': 'Department not found'},
                    status=status.HTTP_404_NOT_FOUND
                )
        elif request.user.role not in ['super_admin', 'university_admin']:
            return Response(
                {'detail': 'You do not have permission to perform this action.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        return super().partial_update(request, *args, **kwargs)
    
    def destroy(self, request, *args, **kwargs):
        """Delete faculty (admin or HoD for their department)"""
        faculty = self.get_object()
        
        if request.user.role == 'hod':
            try:
                department = Department.objects.get(hod=request.user)
                if faculty.department != department:
                    return Response(
                        {'detail': 'You can only delete faculty in your department.'},
                        status=status.HTTP_403_FORBIDDEN
                    )
            except Department.DoesNotExist:
                return Response(
                    {'detail': 'Department not found'},
                    status=status.HTTP_404_NOT_FOUND
                )
        elif request.user.role not in ['super_admin', 'university_admin']:
            return Response(
                {'detail': 'You do not have permission to perform this action.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        return super().destroy(request, *args, **kwargs)
    
    @action(detail=True, methods=['post'], url_path='reset-password')
    def reset_password(self, request, pk=None):
        """Reset faculty password (and create User if missing)"""
        faculty = self.get_object()
        
        # Permission check
        if request.user.role == 'hod':
            try:
                department = Department.objects.get(hod=request.user)
                if faculty.department != department:
                    return Response(
                        {'detail': 'You can only manage faculty in your department.'},
                        status=status.HTTP_403_FORBIDDEN
                    )
            except Department.DoesNotExist:
                return Response(
                    {'detail': 'Department not found'},
                    status=status.HTTP_404_NOT_FOUND
                )
        elif request.user.role not in ['super_admin', 'university_admin']:
            return Response(
                {'detail': 'Permission denied'},
                status=status.HTTP_403_FORBIDDEN
            )

        password = request.data.get('password', 'TeacherPassword123!')
        
        # Ensure User exists
        if not faculty.user:
            from accounts.models import User
            email = faculty.email
            if not email:
                return Response(
                    {'detail': 'Faculty must have an email to create a user account.'},
                    status=status.HTTP_400_BAD_REQUEST
                )
                
            # Check if user exists by email
            user = User.objects.filter(email=email).first()
            if not user:
                username = email.split('@')[0]
                base_username = username
                counter = 1
                while User.objects.filter(username=username).exists():
                    username = f"{base_username}{counter}"
                    counter += 1
                
                # Split name
                name_parts = faculty.name.split(' ', 1)
                first_name = name_parts[0]
                last_name = name_parts[1] if len(name_parts) > 1 else ''
                
                user = User.objects.create_user(
                    username=username,
                    email=email,
                    password=password,
                    role='teacher',
                    first_name=first_name,
                    last_name=last_name
                )
            
            faculty.user = user
            faculty.save()
        
        # Set password
        faculty.user.set_password(password)
        faculty.user.save()
        
        # Update plain text password for reference (optional, based on user request)
        faculty.plain_text_password = password
        faculty.save()
        
        return Response({
            'detail': 'Password reset successfully',
            'username': faculty.user.username,
            'password': password
        })


class FacultyAvailabilityViewSet(viewsets.ModelViewSet):
    """ViewSet for Faculty Availability management"""
    queryset = FacultyAvailability.objects.all()
    serializer_class = FacultyAvailabilitySerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        """Filter availability based on user role and query parameters"""
        queryset = FacultyAvailability.objects.select_related('faculty').all()
        
        # Filter by faculty_id if provided
        faculty_id = self.request.query_params.get('faculty_id')
        if faculty_id:
            queryset = queryset.filter(faculty_id=faculty_id)
        
        # HoD sees only their department's faculty availability
        if self.request.user.role == 'hod':
            try:
                department = Department.objects.get(hod=self.request.user)
                queryset = queryset.filter(faculty__department=department)
            except Department.DoesNotExist:
                queryset = queryset.none()
        
        # University admin sees only their university's faculty
        elif self.request.user.role == 'university_admin':
            queryset = queryset.filter(faculty__department__university=self.request.user.university)
        
        return queryset
    
    @action(detail=False, methods=['post'])
    def bulk_create(self, request):
        """Bulk create availability entries"""
        if not isinstance(request.data, list):
            return Response(
                {'detail': 'Expected a list of availability entries'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        serializer = self.get_serializer(data=request.data, many=True)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class FacultyWorkloadConstraintsViewSet(viewsets.ModelViewSet):
    """ViewSet for Faculty Workload Constraints management"""
    queryset = FacultyWorkloadConstraints.objects.all()
    serializer_class = FacultyWorkloadConstraintsSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        """Filter constraints based on user role and query parameters"""
        queryset = FacultyWorkloadConstraints.objects.select_related('faculty').all()
        
        # Filter by faculty_id if provided
        faculty_id = self.request.query_params.get('faculty_id')
        if faculty_id:
            queryset = queryset.filter(faculty_id=faculty_id)
        
        # HoD sees only their department's faculty constraints
        if self.request.user.role == 'hod':
            try:
                department = Department.objects.get(hod=self.request.user)
                queryset = queryset.filter(faculty__department=department)
            except Department.DoesNotExist:
                queryset = queryset.none()
        
        # University admin sees only their university's faculty
        elif self.request.user.role == 'university_admin':
            queryset = queryset.filter(faculty__department__university=self.request.user.university)
        
        return queryset
    
    @action(detail=False, methods=['post'], url_path='create-defaults')
    def create_defaults(self, request):
        """Create default workload constraints for faculty without constraints"""
        faculty_id = request.data.get('faculty_id')
        
        if not faculty_id:
            return Response(
                {'detail': 'faculty_id is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            faculty = Faculty.objects.get(id=faculty_id)
        except Faculty.DoesNotExist:
            return Response(
                {'detail': 'Faculty not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Check permission
        if request.user.role == 'hod':
            try:
                department = Department.objects.get(hod=request.user)
                if faculty.department != department:
                    return Response(
                        {'detail': 'You can only manage faculty in your department.'},
                        status=status.HTTP_403_FORBIDDEN
                    )
            except Department.DoesNotExist:
                return Response(
                    {'detail': 'Department not found'},
                    status=status.HTTP_404_NOT_FOUND
                )
        
        # Create or get existing constraints
        constraints, created = FacultyWorkloadConstraints.objects.get_or_create(
            faculty=faculty,
            defaults={
                'min_hours_per_week': 12,
                'max_hours_per_week': 18,
                'preferred_hours_per_week': 15,
                'max_hours_per_day': 6,
                'max_consecutive_periods': 3,
            }
        )
        
        serializer = self.get_serializer(constraints)
        status_code = status.HTTP_201_CREATED if created else status.HTTP_200_OK
        return Response(serializer.data, status=status_code)


class RankWorkloadViewSet(viewsets.ModelViewSet):
    """ViewSet for Rank Workload Settings (Admin only)"""
    from .models import RankWorkload
    from .serializers import RankWorkloadSerializer
    
    queryset = RankWorkload.objects.all()
    serializer_class = RankWorkloadSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        # Only admin can see/edit these settings
        if self.request.user.role in ['super_admin', 'university_admin', 'admin']:
            return self.queryset
        return self.queryset.none()
    
    def create(self, request, *args, **kwargs):
        if request.user.role not in ['super_admin', 'university_admin', 'admin']:
            return Response({'detail': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        return super().create(request, *args, **kwargs)
        
    def update(self, request, *args, **kwargs):
        if request.user.role not in ['super_admin', 'university_admin', 'admin']:
            return Response({'detail': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        return super().update(request, *args, **kwargs)
