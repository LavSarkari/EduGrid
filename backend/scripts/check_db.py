import os
import sys
import django

# Add the parent directory (backend) to sys.path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'edugrid_backend.settings')
django.setup()

from accounts.models import User
from universities.models import University, Course, Department
from subjects.models import Subject
from faculty.models import Faculty
from rooms.models import Room
from batches.models import Batch

print("="*50)
print("DATABASE STATUS CHECK")
print("="*50)
print(f"Universities: {University.objects.count()}")
print(f"Users: {User.objects.count()}")
print(f"Courses: {Course.objects.count()}")
print(f"Departments: {Department.objects.count()}")
print(f"Faculty: {Faculty.objects.count()}")
print(f"Subjects: {Subject.objects.count()}")
print(f"Rooms: {Room.objects.count()}")
print(f"Batches: {Batch.objects.count()}")
print("="*50)

if Subject.objects.count() > 0:
    print("\nSample Subjects:")
    for s in Subject.objects.all()[:5]:
        print(f"- {s.code}: {s.name} (Sem {getattr(s, 'semester', 'N/A')})")
