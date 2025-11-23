"""
Timetable Versioning System
Tracks versions, changes, and allows rollback
"""
from django.db import models
from django.contrib.postgres.fields import JSONField
from .models import Timetable
from accounts.models import User


class TimetableVersion(models.Model):
    """
    Version history for timetables
    Stores snapshots of timetables for comparison and rollback
    """
    timetable = models.ForeignKey(Timetable, on_delete=models.CASCADE, related_name='versions')
    version_number = models.IntegerField(default=1)
    
    # Snapshot data
    snapshot_data = models.JSONField(help_text="Complete timetable data snapshot")
    
    # Metadata
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='timetable_versions')
    created_at = models.DateTimeField(auto_now_add=True)
    change_summary = models.TextField(blank=True, help_text="Summary of changes in this version")
    
    # Status
    is_approved = models.BooleanField(default=False)
    is_published = models.BooleanField(default=False)
    is_active = models.BooleanField(default=False)  # Only one active version at a time
    
    # Quality metrics
    conflict_count = models.IntegerField(default=0)
    quality_score = models.FloatField(default=0.0, help_text="Overall quality score (0-100)")
    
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
    
    @classmethod
    def create_snapshot(cls, timetable, user, change_summary=""):
        """Create a new version snapshot"""
        from .serializers import TimetableSerializer
        
        # Get latest version number
        latest_version = cls.objects.filter(timetable=timetable).order_by('-version_number').first()
        new_version_number = (latest_version.version_number + 1) if latest_version else 1
        
        # Serialize timetable data
        snapshot_data = TimetableSerializer(timetable).data
        
        # Count conflicts
        conflict_count = timetable.conflicts.filter(is_resolved=False).count()
        
        # Calculate quality score
        quality_score = cls._calculate_quality_score(timetable)
        
        # Create version
        version = cls.objects.create(
            timetable=timetable,
            version_number=new_version_number,
            snapshot_data=snapshot_data,
            created_by=user,
            change_summary=change_summary,
            conflict_count=conflict_count,
            quality_score=quality_score
        )
        
        return version
    
    @staticmethod
    def _calculate_quality_score(timetable):
        """Calculate quality score based on various metrics"""
        score = 100.0
        
        # Deduct for conflicts
        conflict_count = timetable.conflicts.filter(is_resolved=False).count()
        score -= conflict_count * 5
        
        # Check for gaps in student schedule
        # Check for workload balance
        # Check for room utilization
        # etc.
        
        return max(0.0, min(100.0, score))


class TimetableChangeLog(models.Model):
    """
    Detailed change log for timetable modifications
    Tracks who changed what and when
    """
    timetable = models.ForeignKey(Timetable, on_delete=models.CASCADE, related_name='change_logs')
    version = models.ForeignKey(TimetableVersion, on_delete=models.SET_NULL, null=True, related_name='change_logs')
    
    # Change details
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
    
    entity_type = models.CharField(max_length=50)  # 'cell', 'conflict', etc.
    entity_id = models.IntegerField(null=True, blank=True)
    
    # Before/after data
    before_data = models.JSONField(null=True, blank=True)
    after_data = models.JSONField(null=True, blank=True)
    
    # User and timestamp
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
