from django.db import models


class Subject(models.Model):
    """Subject model - can be global or university-specific"""
    name = models.CharField(max_length=200, db_index=True)
    code = models.CharField(max_length=50, null=True, blank=True, db_index=True)
    university = models.ForeignKey('universities.University', on_delete=models.CASCADE, null=True, blank=True, related_name='subjects', db_index=True, help_text="Null = global subject available to all universities")
    department = models.ForeignKey('universities.Department', on_delete=models.CASCADE, null=True, blank=True, related_name='subjects', db_index=True, help_text="Department that owns this subject")
    
    # Workload & Scheduling Fields
    credits = models.IntegerField(default=3, help_text="Credit value of the subject")
    lectures_per_week = models.IntegerField(default=3, help_text="Number of lectures required per week")
    is_lab = models.BooleanField(default=False, help_text="Is this a practical/lab subject?")
    lab_duration = models.IntegerField(default=2, help_text="Number of consecutive slots required for lab")
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'subjects'
        verbose_name = 'Subject'
        verbose_name_plural = 'Subjects'
        unique_together = [['name', 'university'], ['code', 'university']]  # name/code unique per university (or globally if university is null)
        ordering = ['name']

    
    def __str__(self):
        return f"{self.name} ({self.code})" if self.code else self.name

