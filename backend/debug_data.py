
import os
import django
import sys

# Setup Django environment
sys.path.append('c:\\Users\\LavSarkari\\Desktop\\edugrid\\backend')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'edugrid_backend.settings')
django.setup()

from batches.models import Batch
from curriculum.models import Curriculum
from subjects.models import Subject
from faculty.models import Faculty, FacultySubject

def debug_batch_data(batch_id, semester):
    print(f"Debugging Data for Batch ID: {batch_id}, Semester: {semester}")
    
    try:
        batch = Batch.objects.get(id=batch_id)
        print(f"Batch: {batch.code}")
        print(f"Course: {batch.course.name}, Year: {batch.year}")
    except Batch.DoesNotExist:
        print("Batch not found!")
        return

    # Check Curriculum
    curriculum = Curriculum.objects.filter(
        course=batch.course,
        year=batch.year,
        semester=semester
    )
    print(f"\nCurriculum Entries: {curriculum.count()}")
    for c in curriculum:
        print(f"  - {c.subject.name} ({c.subject.code}): {c.subject.lectures_per_week} lectures/week")
        
        # Check Teachers for this subject
        teachers = FacultySubject.objects.filter(subject=c.subject)
        print(f"    Teachers: {[t.faculty.name for t in teachers]}")

if __name__ == "__main__":
    debug_batch_data(2, 1)
