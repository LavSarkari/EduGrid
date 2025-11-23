from rest_framework import serializers
from .models import Conflict


class ConflictSerializer(serializers.ModelSerializer):
    timetable_title = serializers.CharField(source='timetable.title', read_only=True)
    
    class Meta:
        model = Conflict
        fields = '__all__'
        read_only_fields = ('id', 'created_at', 'updated_at')


class ConflictResolveSerializer(serializers.Serializer):
    """Serializer for resolving conflicts"""
    action = serializers.ChoiceField(choices=['apply_fix', 'regenerate', 'manual'])

