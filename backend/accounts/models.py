from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Custom User model with role support"""
    ROLE_CHOICES = [
        ('super_admin', 'Super Admin'),
        ('university_admin', 'University Admin'),
        ('hod', 'Head of Department'),
        ('teacher', 'Teacher'),
    ]
    
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='teacher')
    university = models.ForeignKey('universities.University', on_delete=models.CASCADE, null=True, blank=True, related_name='users', db_index=True)
    course = models.ForeignKey('universities.Course', on_delete=models.SET_NULL, null=True, blank=True, related_name='users', db_index=True, help_text="Course assignment (primarily for HoDs)")
    is_active = models.BooleanField(default=True)
    onboarding_completed = models.BooleanField(default=False)  # For HoD onboarding
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Legacy properties for backward compatibility
    @property
    def university_id(self):
        return self.university.id if self.university else None
    
    @property
    def course_id(self):
        return self.course.id if self.course else None
    
    class Meta:
        db_table = 'users'
        verbose_name = 'User'
        verbose_name_plural = 'Users'
    
    @property
    def full_name(self):
        """Get full name"""
        return f"{self.first_name} {self.last_name}".strip() or self.username
    
    def __str__(self):
        return f"{self.email} ({self.role})"

