"""
Simple test to verify system is working
"""
import os, sys, django
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'edugrid_backend.settings')
django.setup()

from django.contrib.auth import get_user_model
from batches.models import Batch
from timetables.models import Timetable, TimetableCell
from subjects.models import Subject
from faculty.models import Faculty
from curriculum.models import Curriculum

User = get_user_model()

print("\n" + "="*60)
print("QUICK SYSTEM CHECK")
print("="*60)

# 1. Check HOD
try:
    hod = User.objects.get(email='hod.cse@smslucknow.ac.in')
    print(f"\n✅ HOD exists: {hod.email}")
except:
    print("\n❌ HOD NOT FOUND")
    exit(1)

# 2. Check Batch
try:
    batch = Batch.objects.get(code='CSE-A')
    print(f"✅ Batch exists: {batch.code} (Year {batch.year})")
except:
    print("❌ BATCH CSE-A NOT FOUND")
    exit(1)

# 3. Check Subjects
subjects = Subject.objects.all()
print(f"✅ Subjects: {subjects.count()}")

# 4. Check Faculty
faculty = Faculty.objects.all()
print(f"✅ Faculty: {faculty.count()}")

# 5. Check Curriculum
curriculum = Curriculum.objects.filter(semester=1)
print(f"✅ Curriculum (Sem 1): {curriculum.count()}")

# 6. Check existing timetables
timetables = Timetable.objects.filter(batch=batch)
print(f"✅ Existing Timetables for CSE-A: {timetables.count()}")

if timetables.exists():
    latest = timetables.latest('created_at')
    cells = TimetableCell.objects.filter(timetable=latest)
    print(f"   Latest: {latest.title}")
    print(f"   Cells: {cells.count()}")
    print(f"   Status: {latest.status}")

# 7. Check Teacher
try:
    teacher_user = User.objects.get(email='rajesh.kumar@smslucknow.ac.in')
    print(f"✅ Teacher exists: {teacher_user.email}")
except:
    # Try to find any teacher
    teachers = User.objects.filter(role='teacher')
    if teachers.exists():
        print(f"✅ Teachers found: {teachers.count()}")
        print(f"   Sample: {teachers.first().email}")
    else:
        print("⚠️  No teachers found")

print("\n" + "="*60)
print("SYSTEM CHECK COMPLETE")
print("="*60)
print("\nREADY FOR DEMO:")
print("1. Start servers: cd backend && python manage.py runserver")
print("2. Start frontend: cd edugrid && npm run dev") 
print("3. Login: hod.cse@smslucknow.ac.in / HodPassword123!")
print("4. Create Timetable → CSE-A → Semester 1 → Generate")
print("\n")
