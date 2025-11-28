from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from accounts.models import User


class Faculty(models.Model):
    """Faculty/Teacher model"""
    RANK_CHOICES = [
        ('Professor', 'Professor'),
        ('Associate Professor', 'Associate Professor'),
        ('Assistant Professor', 'Assistant Professor'),
        ('Head of Department', 'Head of Department'),
        ('Lecturer', 'Lecturer'),
    ]

    faculty_id = models.CharField(max_length=50, db_index=True)
    name = models.CharField(max_length=200)
    email = models.EmailField(null=True, blank=True, db_index=True)
    rank = models.CharField(max_length=30, choices=RANK_CHOICES, default='Lecturer')
    department = models.ForeignKey('universities.Department', on_delete=models.CASCADE, related_name='faculty_members', db_index=True, null=True, blank=True)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='faculty_profile')
    
    # Legacy field for backward compatibility
    subject = models.CharField(max_length=200, blank=True, help_text="Primary subject (deprecated, use subjects_many)")
    
    # Plain text password for easy management (as requested by user)
    # NOTE: This is not secure. Only use if explicitly required.
    plain_text_password = models.CharField(
        max_length=255, 
        blank=True, 
        null=True,
        help_text="Teacher's password (stored as plain text for easy management)"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'faculty'
        verbose_name = 'Faculty'
        verbose_name_plural = 'Faculty'
        unique_together = [['faculty_id', 'department']]  # faculty_id unique per department
        ordering = ['name']
    
    # Legacy property for backward compatibility
    @property
    def department_id(self):
        return self.department.id if self.department else None
    
    def __str__(self):
        return f"{self.name} ({self.get_rank_display()})"


class FacultySubject(models.Model):
    """Many-to-many relationship between Faculty and Subjects"""
    faculty = models.ForeignKey(Faculty, on_delete=models.CASCADE, related_name='subjects_taught')
    subject = models.ForeignKey('subjects.Subject', on_delete=models.CASCADE, related_name='faculty_members')
    is_primary = models.BooleanField(default=False)  # Primary subject they teach
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'faculty_subjects'
        verbose_name = 'Faculty Subject'
        verbose_name_plural = 'Faculty Subjects'
        unique_together = [['faculty', 'subject']]
    
    def __str__(self):
        return f"{self.faculty.name} - {self.subject.name}"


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
    reason = models.CharField(max_length=200, blank=True, null=True)
    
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
    """
    faculty = models.OneToOneField(Faculty, on_delete=models.CASCADE, related_name='workload_constraints')
    
    min_hours_per_week = models.IntegerField(default=12, validators=[MinValueValidator(0), MaxValueValidator(40)])
    max_hours_per_week = models.IntegerField(default=18, validators=[MinValueValidator(0), MaxValueValidator(40)])
    preferred_hours_per_week = models.IntegerField(default=15, validators=[MinValueValidator(0), MaxValueValidator(40)])
    max_hours_per_day = models.IntegerField(default=6, validators=[MinValueValidator(1), MaxValueValidator(8)])
    max_consecutive_periods = models.IntegerField(default=3, validators=[MinValueValidator(1), MaxValueValidator(6)])
    
    prefer_morning_shift = models.BooleanField(default=False)
    prefer_afternoon_shift = models.BooleanField(default=False)
    avoid_first_period = models.BooleanField(default=False)
    avoid_last_period = models.BooleanField(default=False)
    
    on_leave = models.BooleanField(default=False)
    leave_start_date = models.DateField(null=True, blank=True)
    leave_end_date = models.DateField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'faculty_workload_constraints'
        verbose_name = 'Faculty Workload Constraint'
        verbose_name_plural = 'Faculty Workload Constraints'
        ordering = ['faculty__name']
    
    def __str__(self):
        return f"{self.faculty.name} - {self.min_hours_per_week}-{self.max_hours_per_week}h/week"
    
    def is_available_on_date(self, date):
        """Check if faculty is available on a specific date"""
        if not self.on_leave:
            return True
        if self.leave_start_date and self.leave_end_date:
            return not (self.leave_start_date <= date <= self.leave_end_date)
        return True


class RankWorkload(models.Model):
    """
    Workload limits based on Faculty Rank (NEP2020 guidelines)
    """
    rank = models.CharField(max_length=30, choices=Faculty.RANK_CHOICES, unique=True)
    min_workload = models.IntegerField(default=12, help_text="Minimum hours per week")
    max_workload = models.IntegerField(default=18, help_text="Maximum hours per week")
    target_workload = models.IntegerField(default=16, help_text="Target/Ideal hours per week")
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'rank_workloads'
        verbose_name = 'Rank Workload'
        verbose_name_plural = 'Rank Workloads'
        ordering = ['rank']
    
    def __str__(self):
        return f"{self.rank}: {self.target_workload}h/week"
