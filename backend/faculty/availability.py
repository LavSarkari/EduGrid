"""
Faculty Availability Management
Tracks faculty availability, preferences, and constraints
"""
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from .models import Faculty


class FacultyAvailability(models.Model):
    """
    Faculty availability matrix
    Tracks when faculty are available, unavailable, or have preferences
    """
    faculty = models.ForeignKey(Faculty, on_delete=models.CASCADE, related_name='availability')
    day = models.CharField(max_length=3, choices=[
        ('Mon', 'Monday'),
        ('Tue', 'Tuesday'),
        ('Wed', 'Wednesday'),
        ('Thu', 'Thursday'),
        ('Fri', 'Friday'),
        ('Sat', 'Saturday'),
    ])
    period = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(8)])
    
    STATUS_CHOICES = [
        ('available', 'Available'),
        ('unavailable', 'Unavailable'),
        ('preferred', 'Preferred'),
    ]
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='available')
    reason = models.CharField(max_length=200, blank=True, null=True)  # e.g., "Meeting", "Leave"
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'faculty_availability'
        verbose_name = 'Faculty Availability'
        verbose_name_plural = 'Faculty Availability'
        unique_together = [['faculty', 'day', 'period']]
        ordering = ['faculty', 'day', 'period']
        indexes = [
            models.Index(fields=['faculty', 'day']),
            models.Index(fields=['status']),
        ]
    
    def __str__(self):
        return f"{self.faculty.name} - {self.day} P{self.period} ({self.status})"


class FacultyWorkloadConstraints(models.Model):
    """
    Faculty workload constraints and preferences
    Defines min/max hours, preferred hours, and other constraints
    """
    faculty = models.OneToOneField(Faculty, on_delete=models.CASCADE, related_name='workload_constraints')
    
    # Hours per week constraints
    min_hours_per_week = models.IntegerField(
        default=12,
        validators=[MinValueValidator(0), MaxValueValidator(40)],
        help_text="Minimum teaching hours per week"
    )
    max_hours_per_week = models.IntegerField(
        default=18,
        validators=[MinValueValidator(0), MaxValueValidator(40)],
        help_text="Maximum teaching hours per week"
    )
    preferred_hours_per_week = models.IntegerField(
        default=15,
        validators=[MinValueValidator(0), MaxValueValidator(40)],
        help_text="Preferred teaching hours per week"
    )
    
    # Daily constraints
    max_hours_per_day = models.IntegerField(
        default=6,
        validators=[MinValueValidator(1), MaxValueValidator(8)],
        help_text="Maximum teaching hours per day"
    )
    max_consecutive_periods = models.IntegerField(
        default=3,
        validators=[MinValueValidator(1), MaxValueValidator(6)],
        help_text="Maximum consecutive teaching periods"
    )
    
    # Preferences
    prefer_morning_shift = models.BooleanField(default=False)
    prefer_afternoon_shift = models.BooleanField(default=False)
    avoid_first_period = models.BooleanField(default=False)
    avoid_last_period = models.BooleanField(default=False)
    
    # Leave/sabbatical
    on_leave = models.BooleanField(default=False)
    leave_start_date = models.DateField(null=True, blank=True)
    leave_end_date = models.DateField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'faculty_workload_constraints'
        verbose_name = 'Faculty Workload Constraint'
        verbose_name_plural = 'Faculty Workload Constraints'
    
    def __str__(self):
        return f"{self.faculty.name} - {self.min_hours_per_week}-{self.max_hours_per_week}h/week"
    
    def is_available_on_date(self, date):
        """Check if faculty is available on a specific date"""
        if not self.on_leave:
            return True
        
        if self.leave_start_date and self.leave_end_date:
            return not (self.leave_start_date <= date <= self.leave_end_date)
        
        return True
