from rest_framework import serializers
from django.contrib.auth.password_validation import validate_password
from .models import User


class UserSerializer(serializers.ModelSerializer):
    """Serializer for User model"""
    full_name = serializers.CharField(read_only=True)
    email = serializers.EmailField(required=True)
    university_id = serializers.IntegerField(source='university.id', read_only=True, allow_null=True)
    course_id = serializers.IntegerField(source='course.id', read_only=True, allow_null=True)
    university_name = serializers.CharField(source='university.name', read_only=True, allow_null=True)
    course_name = serializers.CharField(source='course.name', read_only=True, allow_null=True)
    
    class Meta:
        model = User
        fields = ('id', 'email', 'username', 'first_name', 'last_name', 'full_name', 'role', 'university', 'course', 'university_id', 'course_id', 'university_name', 'course_name', 'onboarding_completed', 'is_active')
        read_only_fields = ('id',)
    
    def validate_email(self, value):
        """Validate and normalize email"""
        if not value or not value.strip():
            raise serializers.ValidationError("Email is required.")
        email = value.strip().lower()
        # Check uniqueness (excluding current instance if updating)
        user_id = self.instance.id if self.instance else None
        if User.objects.filter(email=email).exclude(id=user_id).exists():
            raise serializers.ValidationError("A user with this email already exists.")
        return email


class UserCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating users"""
    password = serializers.CharField(write_only=True, required=True, validators=[validate_password])
    password2 = serializers.CharField(write_only=True, required=True, label='Confirm Password')
    university_code = serializers.CharField(write_only=True, required=False, allow_null=True)

    class Meta:
        model = User
        fields = ('email', 'username', 'password', 'password2', 'first_name', 'last_name', 'role', 'university', 'course', 'university_id', 'course_id', 'university_code')
        extra_kwargs = {
            'university': {'required': False, 'allow_null': True, 'write_only': False},
            'course': {'required': False, 'allow_null': True, 'write_only': False},
        }
    
    def validate(self, attrs):
        # Email is required
        if not attrs.get('email'):
            raise serializers.ValidationError({"email": "Email is required."})
        
        # Validate email format
        email = attrs.get('email', '').strip().lower()
        if not email:
            raise serializers.ValidationError({"email": "Email cannot be empty."})
        attrs['email'] = email
        
        # Check if email already exists
        if User.objects.filter(email=email).exists():
            raise serializers.ValidationError({"email": "A user with this email already exists."})
        
        if attrs['password'] != attrs['password2']:
            raise serializers.ValidationError({"password": "Password fields didn't match."})

        # Handle university_code lookup
        if 'university_code' in attrs:
            code = attrs.pop('university_code')
            if code:
                from universities.models import University
                try:
                    attrs['university'] = University.objects.get(code=code)
                except University.DoesNotExist:
                    raise serializers.ValidationError({"university_code": "Invalid University Code"})
        
        # Handle backward compatibility: if university_id/course_id provided, convert to ForeignKey
        if 'university_id' in attrs:
            university_id = attrs.pop('university_id')
            if university_id and not attrs.get('university'): # Only look up if not already set by code
                from universities.models import University
                try:
                    attrs['university'] = University.objects.get(id=university_id)
                except University.DoesNotExist:
                    raise serializers.ValidationError({"university_id": "Invalid university ID"})
            elif not attrs.get('university'):
                attrs['university'] = None
        
        if 'course_id' in attrs:
            course_id = attrs.pop('course_id')
            if course_id:
                from universities.models import Course
                try:
                    attrs['course'] = Course.objects.get(id=course_id)
                except Course.DoesNotExist:
                    raise serializers.ValidationError({"course_id": "Invalid course ID"})
            else:
                attrs['course'] = None
        
        return attrs
    
    def create(self, validated_data):
        validated_data.pop('password2', None)
        # university_code is already popped in validate
        user = User.objects.create_user(**validated_data)
        return user


class UserLoginSerializer(serializers.Serializer):
    """Serializer for user login"""
    login_id = serializers.CharField()
    password = serializers.CharField(write_only=True)


class UserProfileUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating user profile"""
    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'email')
    
    def validate_email(self, value):
        """Validate email uniqueness"""
        user = self.context['request'].user
        if User.objects.filter(email=value).exclude(pk=user.pk).exists():
            raise serializers.ValidationError("This email is already in use.")
        return value


class ChangePasswordSerializer(serializers.Serializer):
    """Serializer for password change"""
    old_password = serializers.CharField(required=True)
    new_password = serializers.CharField(required=True, validators=[validate_password])
    confirm_password = serializers.CharField(required=True)

    def validate(self, attrs):
        if attrs['new_password'] != attrs['confirm_password']:
            raise serializers.ValidationError({"confirm_password": "Password fields didn't match."})
        return attrs
