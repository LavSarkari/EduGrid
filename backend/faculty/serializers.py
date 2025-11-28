from rest_framework import serializers
from .models import Faculty, FacultyAvailability, FacultyWorkloadConstraints, RankWorkload


class RankWorkloadSerializer(serializers.ModelSerializer):
    class Meta:
        model = RankWorkload
        fields = '__all__'
        read_only_fields = ('id', 'created_at', 'updated_at')


class FacultySerializer(serializers.ModelSerializer):
    email = serializers.EmailField(required=True)
    department_id = serializers.IntegerField(source='department.id', read_only=True, allow_null=True)
    subjects = serializers.SerializerMethodField()
    
    class Meta:
        model = Faculty
        fields = '__all__'
        read_only_fields = ('id', 'created_at', 'updated_at')
        extra_kwargs = {
            'department': {'required': True},
        }
    
    def get_subjects(self, obj):
        """Get list of subjects assigned to this faculty"""
        from .models import FacultySubject
        faculty_subjects = FacultySubject.objects.filter(faculty=obj).select_related('subject')
        return [{'id': fs.subject.id, 'code': fs.subject.code, 'name': fs.subject.name} for fs in faculty_subjects]
    
    def validate_email(self, value):
        """Validate and normalize email"""
        if not value or not value.strip():
            raise serializers.ValidationError("Email is required.")
        email = value.strip().lower()
        return email
    
    def validate(self, attrs):
        """Additional validation"""
        # Handle department_id if provided (backward compatibility)
        if 'department_id' in attrs:
            from universities.models import Department
            try:
                attrs['department'] = Department.objects.get(id=attrs.pop('department_id'))
            except Department.DoesNotExist:
                raise serializers.ValidationError({"department_id": "Invalid department ID"})
        
        # Check if email already exists for another faculty in the same department
        email = attrs.get('email')
        department = attrs.get('department')
        faculty_id = self.instance.id if self.instance else None
        
        if email and department:
            existing = Faculty.objects.filter(email=email, department=department).exclude(id=faculty_id).first()
            if existing:
                raise serializers.ValidationError({"email": "A faculty member with this email already exists in this department."})
        
        return attrs


class FacultyAvailabilitySerializer(serializers.ModelSerializer):
    faculty_name = serializers.CharField(source='faculty.name', read_only=True)
    
    class Meta:
        model = FacultyAvailability
        fields = '__all__'
        read_only_fields = ('id', 'created_at', 'updated_at')
    
    def validate(self, attrs):
        """Ensure no duplicate availability entries"""
        faculty = attrs.get('faculty')
        day = attrs.get('day')
        period = attrs.get('period')
        instance_id = self.instance.id if self.instance else None
        
        # Check for existing entry
        existing = FacultyAvailability.objects.filter(
            faculty=faculty,
            day=day,
            period=period
        ).exclude(id=instance_id).first()
        
        if existing:
            raise serializers.ValidationError({
                "detail": f"Availability entry already exists for {faculty.name} on {day} Period {period}"
            })
        
        return attrs


class FacultyWorkloadConstraintsSerializer(serializers.ModelSerializer):
    faculty_name = serializers.CharField(source='faculty.name', read_only=True)
    faculty_id = serializers.IntegerField(source='faculty.id', read_only=True)
    
    class Meta:
        model = FacultyWorkloadConstraints
        fields = '__all__'
        read_only_fields = ('id', 'created_at', 'updated_at')
    
    def validate(self, attrs):
        """Validate workload constraints"""
        min_hours = attrs.get('min_hours_per_week', 0)
        max_hours = attrs.get('max_hours_per_week', 40)
        preferred_hours = attrs.get('preferred_hours_per_week', 15)
        
        # Ensure min <= preferred <= max
        if min_hours > preferred_hours:
            raise serializers.ValidationError({
                "preferred_hours_per_week": "Preferred hours must be >= minimum hours"
            })
        
        if preferred_hours > max_hours:
            raise serializers.ValidationError({
                "preferred_hours_per_week": "Preferred hours must be <= maximum hours"
            })
        
        # Validate leave dates
        leave_start = attrs.get('leave_start_date')
        leave_end = attrs.get('leave_end_date')
        
        if leave_start and leave_end and leave_start > leave_end:
            raise serializers.ValidationError({
                "leave_end_date": "Leave end date must be after start date"
            })
        
        return attrs
