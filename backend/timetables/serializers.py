from rest_framework import serializers
from .models import Timetable, TimetableCell
from subjects.models import Subject
from rooms.models import Room
from faculty.models import Faculty


class TimetableCellSerializer(serializers.ModelSerializer):
    subject_name = serializers.SerializerMethodField()
    subject_code = serializers.SerializerMethodField() # Added for compact display
    room_code = serializers.SerializerMethodField()
    faculty_name = serializers.SerializerMethodField()
    basket_id = serializers.SerializerMethodField()
    lecture_number = serializers.IntegerField(source='period', read_only=True)
    
    def get_subject_name(self, obj):
        """Get subject name from string field or foreign key relationship"""
        # Priority: string field (for special classes) > foreign key relationship
        if obj.subject_name:
            return obj.subject_name
        return obj.subject.name if obj.subject else None

    def get_subject_code(self, obj):
        return obj.subject.code if obj.subject else None

    
    def get_room_code(self, obj):
        """Get room code from foreign key relationship"""
        # Note: Room doesn't have a separate string field, so we only check FK
        return obj.room.code if obj.room else None
    
    def get_faculty_name(self, obj):
        """Get faculty name from string field or foreign key relationship"""
        # Priority: string field (for special classes) > foreign key relationship
        if obj.faculty_name:
            return obj.faculty_name
        return obj.faculty.name if obj.faculty else None

    def get_basket_id(self, obj):
        if obj.basket_id is not None:
            return obj.basket_id
        return obj.subject.basket_id if obj.subject and obj.subject.is_elective else None
    
    class Meta:
        model = TimetableCell
        fields = '__all__'
        read_only_fields = ('id',)


class TimetableSerializer(serializers.ModelSerializer):
    cells = TimetableCellSerializer(many=True, read_only=True)
    batch_code = serializers.CharField(source='batch.code', read_only=True)
    batch_year = serializers.IntegerField(source='batch.year', read_only=True)
    batch_program = serializers.CharField(source='batch.program', read_only=True)
    owner_email = serializers.CharField(source='owner.email', read_only=True)
    owner = serializers.SerializerMethodField()
    
    class Meta:
        model = Timetable
        fields = '__all__'
        read_only_fields = ('id', 'created_at', 'updated_at', 'owner')
    
    def get_owner(self, obj):
        """Return owner info"""
        if obj.owner:
            return {
                'id': obj.owner.id,
                'email': obj.owner.email,
                'username': obj.owner.username,
                'full_name': obj.owner.full_name,
            }
        return None


class TimetableCreateSerializer(serializers.ModelSerializer):
    cells = TimetableCellSerializer(many=True, required=False)
    
    class Meta:
        model = Timetable
        fields = '__all__'
        read_only_fields = ('id', 'created_at', 'updated_at', 'owner')
    
    def create(self, validated_data):
        cells_data = validated_data.pop('cells', [])
        timetable = Timetable.objects.create(**validated_data)
        for cell_data in cells_data:
            TimetableCell.objects.create(timetable=timetable, **cell_data)
        return timetable


class TimetableGenerateSerializer(serializers.Serializer):
    """Serializer for timetable generation request"""
    batch_id = serializers.IntegerField()
    title = serializers.CharField()
    week = serializers.CharField(required=False, allow_blank=True)
    faculty_availability = serializers.DictField(required=False)
    fixed_classes = serializers.ListField(required=False)
    leaves = serializers.ListField(required=False)

