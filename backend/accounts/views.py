from rest_framework import status, generics, permissions
from rest_framework.decorators import api_view, permission_classes, throttle_classes
from rest_framework.response import Response
from rest_framework.throttling import AnonRateThrottle
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from django.views.decorators.csrf import csrf_exempt
from .models import User
from .serializers import UserSerializer, UserCreateSerializer, UserLoginSerializer



class LoginRateThrottle(AnonRateThrottle):
    """Custom throttle for login endpoint"""
    rate = '5/minute'


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def register(request):
    """Register a new user"""
    serializer = UserCreateSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        refresh = RefreshToken.for_user(user)
        return Response({
            'access_token': str(refresh.access_token),
            'refresh_token': str(refresh),
            'token_type': 'bearer',
            'user': UserSerializer(user).data
        }, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@csrf_exempt
@api_view(['POST'])
@permission_classes([permissions.AllowAny])
@throttle_classes([LoginRateThrottle])
def login(request):
    """Login user and return JWT tokens"""
    serializer = UserLoginSerializer(data=request.data)
    if serializer.is_valid():
        login_id = serializer.validated_data['login_id']
        password = serializer.validated_data['password']
        
        # Search by email OR username
        # There may be duplicate users with same email (legacy data). Prefer an active user,
        # otherwise pick the most recently created user.
        from django.db.models import Q
        users_qs = User.objects.filter(
            Q(email__iexact=login_id) | Q(username__iexact=login_id)
        ).order_by('-is_active', '-created_at')
        
        user = users_qs.first()
        if not user:
            return Response(
                {'detail': 'Invalid credentials'},
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        if not user.is_active:
            return Response(
                {'detail': 'User account is disabled'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        if user.check_password(password):
            # Validate university and course for HoDs
            if user.role == 'hod':
                from universities.models import Department
                try:
                    dept = Department.objects.get(hod=user)
                    if dept.university != user.university:
                        return Response(
                            {'detail': 'You are not authorized to login to this university'},
                            status=status.HTTP_403_FORBIDDEN
                        )
                    if user.course and dept.course != user.course:
                        return Response(
                            {'detail': 'You are not authorized to login to this course'},
                            status=status.HTTP_403_FORBIDDEN
                        )
                except Department.DoesNotExist:
                    return Response(
                        {'detail': 'No department assigned. Please contact administrator.'},
                        status=status.HTTP_403_FORBIDDEN
                    )
            
            refresh = RefreshToken.for_user(user)
            return Response({
                'access_token': str(refresh.access_token),
                'refresh_token': str(refresh),
                'token_type': 'bearer',
                'user': UserSerializer(user).data
            })
        else:
            return Response(
                {'detail': 'Invalid email or password'},
                status=status.HTTP_401_UNAUTHORIZED
            )
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def get_current_user(request):
    """Get current authenticated user"""
    # Use select_related to avoid N+1 queries
    user = User.objects.select_related('university', 'course').get(pk=request.user.pk)
    serializer = UserSerializer(user)
    return Response(serializer.data)


class UserListCreateView(generics.ListCreateAPIView):
    """List all users (admin only)"""
    queryset = User.objects.select_related('university', 'course').all()
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        # Super admin sees all users
        if self.request.user.role == 'super_admin':
            return User.objects.all()
        # University admin sees users in their university
        elif self.request.user.role == 'university_admin':
            return User.objects.filter(university=self.request.user.university)
        # HoD sees users in their department
        elif self.request.user.role == 'hod':
            from universities.models import Department
            try:
                dept = Department.objects.get(hod=self.request.user)
                return User.objects.filter(university=dept.university)
            except Department.DoesNotExist:
                return User.objects.none()
        return User.objects.filter(id=self.request.user.id)


@api_view(['PATCH'])
@permission_classes([permissions.IsAuthenticated])
def update_profile(request):
    """Update user profile details"""
    from .serializers import UserProfileUpdateSerializer
    user = request.user
    serializer = UserProfileUpdateSerializer(user, data=request.data, partial=True, context={'request': request})
    
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def change_password(request):
    """Change user password"""
    from .serializers import ChangePasswordSerializer
    serializer = ChangePasswordSerializer(data=request.data)
    
    if serializer.is_valid():
        user = request.user
        if not user.check_password(serializer.data.get('old_password')):
            return Response({'old_password': ['Wrong password.']}, status=status.HTTP_400_BAD_REQUEST)
        
        user.set_password(serializer.data.get('new_password'))
        user.save()
        
        # Update session auth hash to keep user logged in (if using session auth)
        # For JWT, the token remains valid until expiry, but we could blacklist it if needed.
        # For now, just return success.
        return Response({'message': 'Password updated successfully'}, status=status.HTTP_200_OK)
        
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
