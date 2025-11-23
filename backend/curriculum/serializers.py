from rest_framework import serializers
from .models import Curriculum


class CurriculumSerializer(serializers.ModelSerializer):
    subject_name = serializers.CharField(source='subject.name', read_only=True)
    subject_code = serializers.CharField(source='subject.code', read_only=True)
    
    class Meta:
        model = Curriculum
        fields = '__all__'
        read_only_fields = ('id', 'created_at', 'updated_at')

