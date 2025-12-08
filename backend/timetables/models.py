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
    basket_id = models.IntegerField(null=True, blank=True, help_text='ID of the elective basket if applicable')
    notes = models.TextField(blank=True)
    
    # NEW: Priority Queue fields
    is_special_class = models.BooleanField(
        default=False,
        help_text='Whether this cell is a pre-assigned special class'
    )
    is_break = models.BooleanField(
        default=False,
        help_text='Whether this cell represents a break (e.g. Lunch)'
    )
    priority_level = models.IntegerField(
        choices=[(1, 'Special'), (2, 'Lab'), (3, 'Regular')],
        default=3,
        help_text='Priority level: 1=Special (highest), 2=Lab, 3=Regular (lowest)'
    )
    constraint_violations = models.JSONField(
        default=list,
        blank=True,
        help_text='List of constraints that were violated for this cell'
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'timetable_cells'
        verbose_name = 'Timetable Cell'
        verbose_name_plural = 'Timetable Cells'
        # unique_together = [['timetable', 'day', 'period']]  # REMOVED for Parallel/Elective Support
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


class SpecialClass(models.Model):
    """
    Pre-assigned priority classes defined by HOD
    These get scheduled first (Priority 1) in the generation algorithm
    """
    DAYS = [
        ('Mon', 'Monday'),
        ('Tue', 'Tuesday'),
        ('Wed', 'Wednesday'),
        ('Thu', 'Thursday'),
        ('Fri', 'Friday'),
        ('Sat', 'Saturday'),
    ]
    
    batch = models.ForeignKey(
        Batch,
        on_delete=models.CASCADE,
        related_name='special_classes',
        help_text='Batch/section for this special class'
    )
    subject = models.ForeignKey(
        Subject,
        on_delete=models.CASCADE,
        related_name='special_classes',
        help_text='Subject to be taught'
    )
    teacher = models.ForeignKey(
        Faculty,
        on_delete=models.CASCADE,
        related_name='special_classes',
        help_text='Faculty member assigned'
    )
    day = models.CharField(
        max_length=3,
        choices=DAYS,
        help_text='Day of the week'
    )
    lecture_number = models.IntegerField(
        help_text='Lecture/period number (1-based index, e.g., 1 for first lecture)'
    )
    room = models.ForeignKey(
        Room,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='special_classes',
        help_text='Assigned room (optional, can be auto-assigned)'
    )
    is_lab = models.BooleanField(
        default=False,
        help_text='Whether this is a lab session'
    )
    
    # Metadata
    created_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='special_classes_created',
        help_text='HOD who created this special class'
    )
    semester = models.IntegerField(
        null=True,
        blank=True,
        help_text='Semester for which this special class is defined'
    )
    notes = models.TextField(
        blank=True,
        help_text='Additional notes or instructions'
    )
    is_active = models.BooleanField(
        default=True,
        help_text='Whether this special class is currently active'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'special_classes'
        verbose_name = 'Special Class'
        verbose_name_plural = 'Special Classes'
        unique_together = [['batch', 'day', 'lecture_number', 'semester']]
        ordering = ['day', 'lecture_number']
        indexes = [
            models.Index(fields=['batch', 'semester']),
            models.Index(fields=['teacher']),
            models.Index(fields=['day', 'lecture_number']),
        ]
    
    def __str__(self):
        return f"{self.batch.code} - {self.subject.code} - {self.day} L{self.lecture_number}"


class GenerationConstraintReport(models.Model):
    """
    Track constraint compliance for each timetable generation attempt
    Used for the 40% threshold rule and analytics
    """
    timetable = models.OneToOneField(
        Timetable,
        on_delete=models.CASCADE,
        related_name='constraint_report',
        help_text='Associated timetable'
    )
    
    # Overall statistics
    total_constraints = models.IntegerField(
        default=0,
        help_text='Total number of constraints checked'
    )
    fulfilled_constraints = models.IntegerField(
        default=0,
        help_text='Number of constraints successfully fulfilled'
    )
    unfulfilled_constraints = models.IntegerField(
        default=0,
        help_text='Number of constraints that could not be fulfilled'
    )
    fulfillment_percentage = models.FloatField(
        default=0.0,
        help_text='Percentage of constraints fulfilled (0-100)'
    )
    
    # Detailed breakdowns (stored as JSON for flexibility)
    special_class_conflicts = models.JSONField(
        default=list,
        blank=True,
        help_text='List of special class scheduling conflicts'
    )
    lab_scheduling_issues = models.JSONField(
        default=list,
        blank=True,
        help_text='List of lab scheduling problems (breaks, consecutive slots, etc.)'
    )
    teacher_workload_violations = models.JSONField(
        default=list,
        blank=True,
        help_text='List of teacher workload constraint violations'
    )
    room_capacity_issues = models.JSONField(
        default=list,
        blank=True,
        help_text='List of room capacity problems'
    )
    general_conflicts = models.JSONField(
        default=list,
        blank=True,
        help_text='Other general scheduling conflicts'
    )
    
    # Generation metadata
    generation_successful = models.BooleanField(
        default=False,
        help_text='Whether generation completed successfully (60%+ threshold met)'
    )
    generation_config = models.JSONField(
        default=dict,
        blank=True,
        help_text='Configuration used for generation'
    )
    generation_duration_seconds = models.FloatField(
        null=True,
        blank=True,
        help_text='Time taken to generate timetable'
    )
    
    # Suggestions for improvement
    improvement_suggestions = models.JSONField(
        default=list,
        blank=True,
        help_text='Automated suggestions for improving constraint fulfillment'          
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'generation_constraint_reports'
        verbose_name = 'Generation Constraint Report'
        verbose_name_plural = 'Generation Constraint Reports'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['timetable']),
            models.Index(fields=['generation_successful']),
            models.Index(fields=['fulfillment_percentage']),
        ]
    
    def __str__(self):
        status = '✓' if self.generation_successful else '✗'
        return f"{status} {self.timetable.title} - {self.fulfillment_percentage:.1f}% fulfilled"
    
    def passed_threshold(self, threshold=60.0):
        """Check if generation passed the threshold (default 60% = 40% unfulfilled max)"""
        return self.fulfillment_percentage >= threshold
