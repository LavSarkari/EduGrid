from django.db import models
from timetables.models import Timetable


class Conflict(models.Model):
    """Conflict model for timetable conflicts"""
    CONFLICT_TYPES = [
        ('room_overlap', 'Room Overlap'),
        ('faculty_double_booking', 'Faculty Double Booking'),
        ('room_capacity', 'Room Capacity'),
        ('faculty_unavailable', 'Faculty Unavailable'),
    ]
    
    timetable = models.ForeignKey(Timetable, on_delete=models.CASCADE, related_name='conflicts')
    conflict_type = models.CharField(max_length=50, choices=CONFLICT_TYPES)
    description = models.TextField()
    suggested_solution = models.TextField(null=True, blank=True)
    day = models.CharField(max_length=10, null=True, blank=True)
    period = models.IntegerField(null=True, blank=True)
    is_resolved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'conflicts'
        verbose_name = 'Conflict'
        verbose_name_plural = 'Conflicts'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.conflict_type} - {self.timetable.title}"

