from rest_framework import serializers
from .models import Timetable, TimetableCell
from subjects.models import Subject
from rooms.models import Room
from faculty.models import Faculty


class TimetableCellSerializer(serializers.ModelSerializer):
    subject_name = serializers.CharField(source='subject.name', read_only=True)
    room_code = serializers.CharField(source='room.code', read_only=True)
    faculty_name = serializers.CharField(source='faculty.name', read_only=True)
    lecture_number = serializers.IntegerField(source='period', read_only=True)
    
    class Meta:
        model = TimetableCell
        fields = '__all__'
        read_only_fields = ('id',)


class TimetableSerializer(serializers.ModelSerializer):
    cells = TimetableCellSerializer(many=True, read_only=True)
    batch_code = serializers.CharField(source='batch.code', read_only=True)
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

