from django.db import models
from batches.models import Batch
from subjects.models import Subject
from universities.models import University

class Student(models.Model):
    """Student model for elective tracking"""
    name = models.CharField(max_length=200)
    student_id = models.CharField(max_length=50, unique=True, help_text="Unique University ID/Roll Number")
    email = models.EmailField(unique=True, null=True, blank=True)
    
    batch = models.ForeignKey(Batch, on_delete=models.CASCADE, related_name='students')
    university = models.ForeignKey(University, on_delete=models.CASCADE, related_name='students', null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'students'
        verbose_name = 'Student'
        verbose_name_plural = 'Students'
        ordering = ['student_id']

    def __str__(self):
        return f"{self.name} ({self.student_id})"


class StudentElective(models.Model):
    """Tracks which elective a student has chosen for a specific basket"""
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='electives')
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='student_selections')
    basket_id = models.IntegerField(help_text="ID of the elective basket/group")
    
    assigned_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'student_electives'
        verbose_name = 'Student Elective Selection'
        verbose_name_plural = 'Student Elective Selections'
        unique_together = [['student', 'basket_id']] # Critical: One elective per basket
        indexes = [
            models.Index(fields=['student', 'basket_id']),
            models.Index(fields=['subject']),
        ]

    def __str__(self):
        return f"{self.student.student_id} - {self.subject.code} (Basket {self.basket_id})"
