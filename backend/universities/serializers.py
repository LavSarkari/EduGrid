from rest_framework import serializers
from .models import University, Course, Department


class UniversitySerializer(serializers.ModelSerializer):
    admin_name = serializers.CharField(source='admin.full_name', read_only=True)
    admin_email = serializers.CharField(source='admin.email', read_only=True)
    
    class Meta:
        model = University
        fields = '__all__'
        read_only_fields = ('id', 'created_at', 'updated_at')


class CourseSerializer(serializers.ModelSerializer):
    university_name = serializers.CharField(source='university.name', read_only=True)
    
    class Meta:
        model = Course
        fields = '__all__'
        read_only_fields = ('id', 'created_at', 'updated_at')


class DepartmentSerializer(serializers.ModelSerializer):
    university_name = serializers.CharField(source='university.name', read_only=True)
    course_name = serializers.CharField(source='course.name', read_only=True)
    course = CourseSerializer(read_only=True)  # Include full course details
    hod_name = serializers.CharField(source='hod.full_name', read_only=True)
    hod_email = serializers.CharField(source='hod.email', read_only=True)
    
    class Meta:
        model = Department
        fields = '__all__'
        read_only_fields = ('id', 'created_at', 'updated_at')

