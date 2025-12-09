from rest_framework import serializers
from .models import Curriculum
from subjects.serializers import SubjectSerializer

def get_subject_queryset():
    from subjects.models import Subject
    return Subject.objects.all()

class CurriculumSerializer(serializers.ModelSerializer):
    subject = SubjectSerializer(read_only=True)
    subject_id = serializers.PrimaryKeyRelatedField(
        queryset=get_subject_queryset, source='subject', write_only=True
    )
    
    class Meta:
        model = Curriculum
        fields = '__all__'
        read_only_fields = ('id', 'created_at', 'updated_at')

