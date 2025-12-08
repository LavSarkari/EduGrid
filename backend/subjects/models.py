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
    
    # Elective Support
    is_elective = models.BooleanField(default=False, help_text="Is this an elective subject?")
    basket_id = models.IntegerField(null=True, blank=True, help_text="ID of the elective group/basket (if elective)")
    max_capacity = models.IntegerField(default=60, help_text="Maximum student capacity for this subject")
    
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


class ElectiveGroup(models.Model):
    """
    Metadata for an elective basket (for parallel scheduling rules)
    Note: The actual grouping is defined by subject.basket_id
    """
    name = models.CharField(max_length=200, help_text="Display name for this elective group (e.g. 'AI Electives')")
    basket_id = models.IntegerField(unique=True, help_text="Must match Subject.basket_id")
    
    parallel_scheduling = models.BooleanField(default=True, help_text="If True, all subjects in this basket are scheduled in the same slot")
    
    university = models.ForeignKey('universities.University', on_delete=models.CASCADE, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'timetable_elective_groups'
        verbose_name = 'Elective Group'
        verbose_name_plural = 'Elective Groups'

    def __str__(self):
        return f"{self.name} (Basket {self.basket_id})"

