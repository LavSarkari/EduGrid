from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator


class Curriculum(models.Model):
    """Curriculum model - defines which subjects each year/semester has"""
    course = models.ForeignKey('universities.Course', on_delete=models.CASCADE, related_name='curriculum_entries', db_index=True, null=True, blank=True)
    year = models.IntegerField()  # 1st year, 2nd year, etc.
    semester = models.IntegerField(default=1)  # Semester number (1 or 2)
    subject = models.ForeignKey('subjects.Subject', on_delete=models.CASCADE, related_name='curriculum_entries')
    is_core = models.BooleanField(default=True)  # Core subject vs elective
    credits = models.IntegerField(default=3)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'curriculum'
        verbose_name = 'Curriculum'
        verbose_name_plural = 'Curriculum'
        unique_together = [['course', 'year', 'semester', 'subject']]
        ordering = ['course', 'year', 'semester']
    
    # Legacy property for backward compatibility
    @property
    def course_id(self):
        return self.course.id if self.course else None
    
    def __str__(self):
        return f"Year {self.year} Sem {self.semester} - {self.subject.name}"


class ElectiveGroup(models.Model):
    """Elective group - a set of elective subjects where students choose one"""
    code = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=200)
    course = models.ForeignKey('universities.Course', on_delete=models.CASCADE, related_name='elective_groups')
    
    year = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(6)])
    semester = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(2)])
    
    min_students_per_option = models.IntegerField(default=15)
    max_students_per_option = models.IntegerField(default=40)
    parallel_scheduling = models.BooleanField(default=True)
    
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
    """Individual elective option within an elective group"""
    elective_group = models.ForeignKey(ElectiveGroup, on_delete=models.CASCADE, related_name='options')
    subject = models.ForeignKey('subjects.Subject', on_delete=models.CASCADE, related_name='elective_options')
    
    max_capacity = models.IntegerField(default=40)
    current_enrollment = models.IntegerField(default=0)
    
    is_available = models.BooleanField(default=True)
    availability_reason = models.CharField(max_length=200, blank=True)
    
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
        return self.current_enrollment >= self.max_capacity
    
    @property
    def available_seats(self):
        return max(0, self.max_capacity - self.current_enrollment)


class StudentElectiveChoice(models.Model):
    """Student's choice for an elective group"""
    batch = models.ForeignKey('batches.Batch', on_delete=models.CASCADE, related_name='elective_choices')
    elective_group = models.ForeignKey(ElectiveGroup, on_delete=models.CASCADE, related_name='student_choices')
    elective_option = models.ForeignKey(ElectiveOption, on_delete=models.CASCADE, related_name='student_choices')
    
    student_roll_number = models.CharField(max_length=50, blank=True)
    student_name = models.CharField(max_length=200, blank=True)
    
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
        
        if old_option and old_option != self.elective_option:
            old_option.current_enrollment = StudentElectiveChoice.objects.filter(
                elective_option=old_option
            ).count()
            old_option.save()
        
        self.elective_option.current_enrollment = StudentElectiveChoice.objects.filter(
            elective_option=self.elective_option
        ).count()
        self.elective_option.save()
