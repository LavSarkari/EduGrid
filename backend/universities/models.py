from django.db import models
from accounts.models import User


class University(models.Model):
    """University/Institution model"""
    name = models.CharField(max_length=200, unique=True)
    code = models.CharField(max_length=50, unique=True, db_index=True)
    address = models.TextField(blank=True)
    contact_email = models.EmailField(blank=True)
    contact_phone = models.CharField(max_length=20, blank=True)
    admin = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='administered_universities')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'universities'
        verbose_name = 'University'
        verbose_name_plural = 'Universities'
        ordering = ['name']
    
    def __str__(self):
        return self.name


class Course(models.Model):
    """Course/Program model (B.Tech, BBA, etc.)"""
    university = models.ForeignKey(University, on_delete=models.CASCADE, related_name='courses')
    name = models.CharField(max_length=200)  # e.g., "B.Tech Computer Science"
    code = models.CharField(max_length=50)  # e.g., "BTECH-CSE"
    duration_years = models.IntegerField(default=4)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'courses'
        verbose_name = 'Course'
        verbose_name_plural = 'Courses'
        unique_together = [['university', 'code']]
        ordering = ['name']
    
    def __str__(self):
        return f"{self.name} ({self.university.name})"


class Department(models.Model):
    """Department model"""
    university = models.ForeignKey(University, on_delete=models.CASCADE, related_name='departments')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='departments', null=True, blank=True)
    name = models.CharField(max_length=200)  # e.g., "Computer Science Department"
    code = models.CharField(max_length=50)  # e.g., "CSE"
    hod = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='managed_departments')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'departments'
        verbose_name = 'Department'
        verbose_name_plural = 'Departments'
        unique_together = [['university', 'code']]
        ordering = ['name']
    
    def __str__(self):
        return f"{self.name} - {self.university.name}"

