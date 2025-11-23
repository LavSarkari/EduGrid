from django.db import models
from django.core.validators import MinValueValidator



class Batch(models.Model):
    """Batch/Class model"""
    code = models.CharField(max_length=50, db_index=True)
    program = models.CharField(max_length=200)  # Legacy field
    year = models.IntegerField(db_index=True)
    section = models.CharField(max_length=10, db_index=True)
    department = models.ForeignKey('universities.Department', on_delete=models.CASCADE, related_name='batches', db_index=True, null=True, blank=True)
    course = models.ForeignKey('universities.Course', on_delete=models.CASCADE, related_name='batches', db_index=True, null=True, blank=True)
    university = models.ForeignKey('universities.University', on_delete=models.CASCADE, related_name='batches', db_index=True, null=True, blank=True)
    student_count = models.IntegerField(default=0, validators=[MinValueValidator(0)])  # Number of students in batch
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    
    class Meta:
        db_table = 'batches'
        verbose_name = 'Batch'
        verbose_name_plural = 'Batches'
        unique_together = [['code', 'department']]  # code unique per department
        ordering = ['code']
    
    # Legacy properties for backward compatibility
    @property
    def department_id(self):
        return self.department.id if self.department else None
    
    @property
    def course_id(self):
        return self.course.id if self.course else None
    
    def __str__(self):
        return f"{self.code} - {self.program} Year {self.year}"

