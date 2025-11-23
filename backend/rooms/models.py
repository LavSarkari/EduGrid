from django.db import models


class Room(models.Model):
    """Room/Classroom model"""
    ROOM_TYPES = [
        ('Lecture', 'Lecture Hall'),
        ('Lab', 'Laboratory'),
        ('Seminar', 'Seminar Room'),
        ('Tutorial', 'Tutorial Room'),
    ]
    
    code = models.CharField(max_length=50, db_index=True)
    capacity = models.IntegerField()
    room_type = models.CharField(max_length=20, choices=ROOM_TYPES, default='Lecture')
    department = models.ForeignKey('universities.Department', on_delete=models.CASCADE, null=True, blank=True, related_name='rooms', db_index=True, help_text="Null = shared/university-wide")
    university = models.ForeignKey('universities.University', on_delete=models.CASCADE, related_name='rooms', db_index=True, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    
    class Meta:
        db_table = 'rooms'
        verbose_name = 'Room'
        verbose_name_plural = 'Rooms'
        unique_together = [['code', 'university']]  # code unique per university
        ordering = ['code']
    
    # Legacy properties for backward compatibility
    @property
    def department_id(self):
        return self.department.id if self.department else None
    
    @property
    def university_id(self):
        return self.university.id if self.university else None
    
    def __str__(self):
        return f"{self.code} ({self.room_type}, Capacity: {self.capacity})"

