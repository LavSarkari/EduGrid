import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'edugrid_backend.settings')
django.setup()

from curriculum.models import Curriculum
from batches.models import Batch
from subjects.models import Subject

# Get first batch
batch = Batch.objects.first()
print(f"Batch: {batch}")
print(f"Course: {batch.course.name if batch.course else 'None'}")
print(f"Year: {batch.year}")


# Check all curriculum entries
print(f"\nAll curriculum entries:")
curricula = Curriculum.objects.all()
print(f"Total: {curricula.count()}")

for c in curricula[:15]:
    print(f"  Course: {c.course.name}, Year: {c.year}, Sem: {c.semester}, Subject: {c.subject.name}, Credits: {c.credits}")

# Check specific batch curriculum
print(f"\nCurriculum for batch's course (ID: {batch.course_id}, Year: {batch.year}):")
batch_curricula = Curriculum.objects.filter(course_id=batch.course_id, year=batch.year)
print(f"Count: {batch_curricula.count()}")
for c in batch_curricula:
    print(f"  Semester {c.semester}: {c.subject.name} ({c.credits} credits)")
