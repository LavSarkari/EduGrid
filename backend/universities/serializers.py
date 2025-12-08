from rest_framework import serializers
from .models import University, Course, Department
from accounts.models import User


class UniversitySerializer(serializers.ModelSerializer):
    admin_name = serializers.CharField(source='admin.full_name', read_only=True)
    admin_email = serializers.CharField(source='admin.email', read_only=True)
    
    class Meta:
        model = University
        fields = '__all__'
        read_only_fields = ('id', 'created_at', 'updated_at')


class UniversityRegistrationSerializer(serializers.Serializer):
    """Serializer for unified University + Admin registration"""
    # University Details
    name = serializers.CharField(max_length=200)
    code = serializers.CharField(max_length=50)
    address = serializers.CharField(required=False, allow_blank=True)
    contact_email = serializers.EmailField(required=False, allow_blank=True)
    contact_phone = serializers.CharField(required=False, allow_blank=True)
    
    # Admin Details
    admin_email = serializers.EmailField()
    admin_password = serializers.CharField(write_only=True, min_length=8)
    admin_first_name = serializers.CharField(required=False, allow_blank=True)
    admin_last_name = serializers.CharField(required=False, allow_blank=True)
    
    def validate(self, data):
        # Check if University Code/Name exists
        if University.objects.filter(code=data['code']).exists():
            raise serializers.ValidationError({'code': 'University with this code already exists.'})
        if University.objects.filter(name=data['name']).exists():
            raise serializers.ValidationError({'name': 'University with this name already exists.'})
            
        # Check if Admin Email exists
        if User.objects.filter(email=data['admin_email']).exists():
            raise serializers.ValidationError({'admin_email': 'User with this email already exists.'})
            
        return data


class CourseSerializer(serializers.ModelSerializer):
    university_name = serializers.CharField(source='university.name', read_only=True)
    
    class Meta:
        model = Course
        fields = '__all__'
        read_only_fields = ('id', 'created_at', 'updated_at')


class DepartmentSerializer(serializers.ModelSerializer):
    university_name = serializers.CharField(source='university.name', read_only=True)
    course_name = serializers.CharField(source='course.name', read_only=True)
    # course = CourseSerializer(read_only=True)  # Removed to allow writing
    hod_name = serializers.CharField(source='hod.full_name', read_only=True)
    hod_email = serializers.CharField(source='hod.email', read_only=True)
    
    class Meta:
        model = Department
        fields = '__all__'
        read_only_fields = ('id', 'created_at', 'updated_at')

