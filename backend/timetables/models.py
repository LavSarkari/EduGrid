from django.db import models
from accounts.models import User
from batches.models import Batch
from subjects.models import Subject
from rooms.models import Room
from faculty.models import Faculty


class Timetable(models.Model):
    """Timetable model"""
    title = models.CharField(max_length=200)
    batch = models.ForeignKey(Batch, on_delete=models.CASCADE, related_name='timetables', null=True, blank=True)
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='timetables')
    week = models.CharField(max_length=50, null=True, blank=True)
    semester = models.IntegerField(null=True, blank=True)
    
    STATUS_CHOICES = [
        ('DRAFT', 'Draft'),
        ('APPROVED', 'Approved'),
        ('ARCHIVED', 'Archived'),
    ]
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='DRAFT')
    config = models.JSONField(default=dict, help_text="Generation configuration (days, timings, etc.)")
    
    # Analytics fields
    quality_score = models.FloatField(null=True, blank=True)
    total_conflicts = models.IntegerField(default=0)
    workload_balance_score = models.FloatField(null=True, blank=True)
    constraint_satisfaction_rate = models.FloatField(null=True, blank=True)
    room_utilization_percentage = models.FloatField(null=True, blank=True)
    avg_gaps_per_day = models.FloatField(null=True, blank=True)
    
    is_approved = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'timetables'
        verbose_name = 'Timetable'
        verbose_name_plural = 'Timetables'
        ordering = ['-created_at']
    
    def __str__(self):
        if self.batch:
            return f"{self.title} - {self.batch.code}"
        return self.title


class TimetableCell(models.Model):
    """Individual cell in a timetable"""
    DAYS = [
        ('Mon', 'Monday'),
        ('Tue', 'Tuesday'),
        ('Wed', 'Wednesday'),
        ('Thu', 'Thursday'),
        ('Fri', 'Friday'),
        ('Sat', 'Saturday'),
    ]
    
    timetable = models.ForeignKey(Timetable, on_delete=models.CASCADE, related_name='cells')
    day = models.CharField(max_length=10)
    period = models.IntegerField()
    
    # Subject assignment
    subject = models.ForeignKey(Subject, on_delete=models.SET_NULL, null=True, blank=True, related_name='timetable_cells')
    subject_name = models.CharField(max_length=200, blank=True)
    
    # Faculty assignment
    faculty = models.ForeignKey(Faculty, on_delete=models.SET_NULL, null=True, blank=True, related_name='timetable_cells')
    faculty_name = models.CharField(max_length=200, blank=True)
    
    # Room assignment
    room = models.ForeignKey(Room, on_delete=models.SET_NULL, null=True, blank=True, related_name='timetable_cells')
    room_code = models.CharField(max_length=50, blank=True)
    
    # NEW: Multi-table support
    table_type = models.CharField(
        max_length=20,
        choices=[('BATCH', 'Batch'), ('TEACHER', 'Teacher'), ('LAB', 'Lab')],
        default='BATCH',
        help_text='Type of timetable view this cell belongs to'
    )
    table_ref_id = models.IntegerField(
        null=True,
        blank=True,
        help_text='ID of the entity (batch_id, teacher_id, or lab_id)'
    )
    
    # Metadata
    is_lab = models.BooleanField(default=False)
    is_elective = models.BooleanField(default=False)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'timetable_cells'
        verbose_name = 'Timetable Cell'
        verbose_name_plural = 'Timetable Cells'
        unique_together = [['timetable', 'day', 'period']]
        ordering = ['day', 'period']
        indexes = [
            models.Index(fields=['day', 'period']),
            models.Index(fields=['subject']),
            models.Index(fields=['faculty']),
            models.Index(fields=['room']),
            models.Index(fields=['table_type', 'table_ref_id']),
        ]
    
    def __str__(self):
        return f"{self.timetable.title} - {self.day} Period {self.period}"


class TimetableVersion(models.Model):
    """Version history for timetables"""
    timetable = models.ForeignKey(Timetable, on_delete=models.CASCADE, related_name='versions')
    version_number = models.IntegerField(default=1)
    
    snapshot_data = models.JSONField(help_text="Complete timetable data snapshot")
    
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='timetable_versions')
    created_at = models.DateTimeField(auto_now_add=True)
    change_summary = models.TextField(blank=True)
    
    is_approved = models.BooleanField(default=False)
    is_published = models.BooleanField(default=False)
    is_active = models.BooleanField(default=False)
    
    conflict_count = models.IntegerField(default=0)
    quality_score = models.FloatField(default=0.0)
    
    class Meta:
        db_table = 'timetable_versions'
        verbose_name = 'Timetable Version'
        verbose_name_plural = 'Timetable Versions'
        unique_together = [['timetable', 'version_number']]
        ordering = ['-version_number']
        indexes = [
            models.Index(fields=['timetable', 'version_number']),
            models.Index(fields=['is_active']),
        ]
    
    def __str__(self):
        return f"{self.timetable.title} v{self.version_number}"


class TimetableChangeLog(models.Model):
    """Detailed change log for timetable modifications"""
    timetable = models.ForeignKey(Timetable, on_delete=models.CASCADE, related_name='change_logs')
    version = models.ForeignKey(TimetableVersion, on_delete=models.SET_NULL, null=True, related_name='change_logs')
    
    change_type = models.CharField(max_length=50, choices=[
        ('create', 'Created'),
        ('update_cell', 'Updated Cell'),
        ('delete_cell', 'Deleted Cell'),
        ('swap_cells', 'Swapped Cells'),
        ('resolve_conflict', 'Resolved Conflict'),
        ('approve', 'Approved'),
        ('publish', 'Published'),
        ('rollback', 'Rolled Back'),
    ])
    
    entity_type = models.CharField(max_length=50)
    entity_id = models.IntegerField(null=True, blank=True)
    
    before_data = models.JSONField(null=True, blank=True)
    after_data = models.JSONField(null=True, blank=True)
    
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    reason = models.TextField(blank=True)
    
    class Meta:
        db_table = 'timetable_change_logs'
        verbose_name = 'Timetable Change Log'
        verbose_name_plural = 'Timetable Change Logs'
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['timetable', 'timestamp']),
            models.Index(fields=['change_type']),
        ]
    
    def __str__(self):
        return f"{self.timetable.title} - {self.change_type} by {self.user}"
