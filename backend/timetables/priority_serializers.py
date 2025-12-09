"""
Serializers for Priority Queue timetable generation
"""
from rest_framework import serializers
from .models import SpecialClass, GenerationConstraintReport
from batches.models import Batch
from subjects.models import Subject
from faculty.models import Faculty
from rooms.models import Room


class SpecialClassSerializer(serializers.ModelSerializer):
    """Serializer for special class assignments"""
    batch_name = serializers.CharField(source='batch.code', read_only=True)
    subject_name = serializers.CharField(source='subject.name', read_only=True)
    teacher_name = serializers.CharField(source='teacher.name', read_only=True)
    room_code = serializers.CharField(source='room.code', read_only=True, allow_null=True)
    
    class Meta:
        model = SpecialClass
        fields = [
            'id', 'batch', 'batch_name', 'subject', 'subject_name',
            'teacher', 'teacher_name', 'day', 'lecture_number',
            'room', 'room_code', 'is_lab', 'semester', 'notes',
            'is_active', 'created_by', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_by', 'created_at', 'updated_at']
    
    def validate(self, data):
        """Validate special class doesn't conflict"""
        batch = data.get('batch')
        day = data.get('day')
        lecture_number = data.get('lecture_number')
        semester = data.get('semester')
        
        # Check for existing special class at same slot
        existing = SpecialClass.objects.filter(
            batch=batch,
            day=day,
            lecture_number=lecture_number,
            semester=semester,
            is_active=True
        )
        
        # Exclude current instance if updating
        if self.instance:
            existing = existing.exclude(id=self.instance.id)
        
        if existing.exists():
            raise serializers.ValidationError(
                f"Special class already exists for {batch.code} on {day} at lecture {lecture_number}"
            )
        
        return data


class GenerationConstraintReportSerializer(serializers.ModelSerializer):
    """Serializer for constraint reports"""
    timetable_title = serializers.CharField(source='timetable.title', read_only=True)
    passed_threshold = serializers.SerializerMethodField()
    
    class Meta:
        model = GenerationConstraintReport
        fields = [
            'id', 'timetable', 'timetable_title',
            'total_constraints', 'fulfilled_constraints', 'unfulfilled_constraints',
            'fulfillment_percentage', 'passed_threshold',
            'special_class_conflicts', 'lab_scheduling_issues',
            'teacher_workload_violations', 'room_capacity_issues', 'general_conflicts',
            'generation_successful', 'generation_config', 'generation_duration_seconds',
            'improvement_suggestions', 'created_at'
        ]
        read_only_fields = fields
    
    def get_passed_threshold(self, obj):
        """Check if passed 60% threshold"""
        return obj.passed_threshold()





class AdHocSpecialClassSerializer(serializers.Serializer):
    """Serializer for ad-hoc special classes in generation request"""
    teacher_name = serializers.CharField(max_length=100)
    subject_name = serializers.CharField(max_length=100)
    day = serializers.ChoiceField(choices=['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'])
    period = serializers.IntegerField(min_value=1, max_value=10)
    
    
class PriorityQueueConfigSerializer(serializers.Serializer):
    """Serializer for generation configuration"""
    batch_ids = serializers.ListField(
        child=serializers.IntegerField(),
        help_text='List of batch IDs to generate timetables for'
    )
    semester = serializers.IntegerField(
        min_value=1,
        max_value=8,
        help_text='Semester number'
    )
    working_days = serializers.ListField(
        child=serializers.ChoiceField(choices=['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat']),
        help_text='List of working days'
    )
    lectures_per_day = serializers.IntegerField(
        min_value=4,
        max_value=10,
        help_text='Number of lectures/periods per day'
    )
    special_classes = serializers.ListField(
        child=AdHocSpecialClassSerializer(),
        required=False,
        default=list,
        help_text='List of ad-hoc special classes'
    )

    # Optional: List of elective IDs to include
    selected_electives = serializers.ListField(
        child=serializers.IntegerField(),
        required=False,
        default=list,
        help_text='List of elective subject IDs to include/enable'
    )
    
    def validate_working_days(self, value):
        """Ensure at least 5 working days"""
        if len(value) < 5:
            raise serializers.ValidationError("At least 5 working days required")
        return value
