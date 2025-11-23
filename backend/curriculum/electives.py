"""
Elective Management System
Handles elective groups, options, and student choices
"""
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from subjects.models import Subject
from batches.models import Batch


class ElectiveGroup(models.Model):
    """
    Elective group - a set of elective subjects where students choose one
    Example: "Technical Elective 1" with options [ML, Blockchain, IoT]
    """
    code = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=200)
    course = models.ForeignKey('universities.Course', on_delete=models.CASCADE, related_name='elective_groups')
    
    year = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(6)])
    semester = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(2)])
    
    # Constraints
    min_students_per_option = models.IntegerField(
        default=15,
        help_text="Minimum students required to run an elective option"
    )
    max_students_per_option = models.IntegerField(
        default=40,
        help_text="Maximum students allowed per elective option"
    )
    
    # Scheduling preferences
    parallel_scheduling = models.BooleanField(
        default=True,
        help_text="If True, all elective options run at the same time"
    )
    
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'elective_groups'
        verbose_name = 'Elective Group'
        verbose_name_plural = 'Elective Groups'
        unique_together = [['course', 'year', 'semester', 'code']]
        ordering = ['course', 'year', 'semester', 'code']
    
    def __str__(self):
        return f"{self.name} (Year {self.year}, Sem {self.semester})"


class ElectiveOption(models.Model):
    """
    Individual elective option within an elective group
    Example: "Machine Learning" as an option in "Technical Elective 1"
    """
    elective_group = models.ForeignKey(ElectiveGroup, on_delete=models.CASCADE, related_name='options')
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='elective_options')
    
    # Constraints
    max_capacity = models.IntegerField(
        default=40,
        help_text="Maximum students for this specific option"
    )
    
    # Current enrollment (calculated field)
    current_enrollment = models.IntegerField(default=0)
    
    # Availability
    is_available = models.BooleanField(default=True)
    availability_reason = models.CharField(
        max_length=200,
        blank=True,
        help_text="Reason if unavailable (e.g., 'No faculty available')"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'elective_options'
        verbose_name = 'Elective Option'
        verbose_name_plural = 'Elective Options'
        unique_together = [['elective_group', 'subject']]
        ordering = ['elective_group', 'subject']
    
    def __str__(self):
        return f"{self.subject.name} (in {self.elective_group.name})"
    
    @property
    def is_full(self):
        """Check if this elective option is at capacity"""
        return self.current_enrollment >= self.max_capacity
    
    @property
    def available_seats(self):
        """Calculate available seats"""
        return max(0, self.max_capacity - self.current_enrollment)


class StudentElectiveChoice(models.Model):
    """
    Student's choice for an elective group
    Tracks which elective option each student chose
    """
    batch = models.ForeignKey(Batch, on_delete=models.CASCADE, related_name='elective_choices')
    elective_group = models.ForeignKey(ElectiveGroup, on_delete=models.CASCADE, related_name='student_choices')
    elective_option = models.ForeignKey(ElectiveOption, on_delete=models.CASCADE, related_name='student_choices')
    
    # For student tracking (if individual student model exists)
    student_roll_number = models.CharField(max_length=50, blank=True)
    student_name = models.CharField(max_length=200, blank=True)
    
    # Metadata
    choice_date = models.DateTimeField(auto_now_add=True)
    is_confirmed = models.BooleanField(default=False)
    
    class Meta:
        db_table = 'student_elective_choices'
        verbose_name = 'Student Elective Choice'
        verbose_name_plural = 'Student Elective Choices'
        unique_together = [['batch', 'elective_group', 'student_roll_number']]
        ordering = ['elective_group', 'elective_option']
    
    def __str__(self):
        return f"{self.batch.code} - {self.elective_option.subject.name}"
    
    def save(self, *args, **kwargs):
        """Update enrollment count when saving"""
        is_new = self.pk is None
        old_option = None
        
        if not is_new:
            old_choice = StudentElectiveChoice.objects.get(pk=self.pk)
            old_option = old_choice.elective_option
        
        super().save(*args, **kwargs)
        
        # Update enrollment counts
        if old_option and old_option != self.elective_option:
            old_option.current_enrollment = StudentElectiveChoice.objects.filter(
                elective_option=old_option
            ).count()
            old_option.save()
        
        self.elective_option.current_enrollment = StudentElectiveChoice.objects.filter(
            elective_option=self.elective_option
        ).count()
        self.elective_option.save()
