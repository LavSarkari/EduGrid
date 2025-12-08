import os
import django
import sys
import pandas as pd
from io import BytesIO

# Setup Django environment
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'edugrid_backend.settings')
django.setup()

# Redirect stdout to file
sys.stdout = open('e2e_log.txt', 'w', encoding='utf-8')

from faculty.models import Faculty, FacultySubject, RankWorkload
from subjects.models import Subject
from batches.models import Batch
from rooms.models import Room
from curriculum.models import Curriculum
from timetables.models import Timetable
from imports.services import ImportService
from timetables.priority_queue_generator import PriorityQueueGenerator

def run_e2e_test():
    print("🚀 Starting End-to-End System Verification...")
    
    # 0. Cleanup Data
    print("\n0️⃣  Cleaning up old test data...")
    Timetable.objects.all().delete()
    FacultySubject.objects.all().delete()
    Curriculum.objects.all().delete()
    Batch.objects.all().delete()
    Faculty.objects.all().delete()
    Subject.objects.all().delete()
    Room.objects.all().delete()
    # Don't delete University/Course/Dept/RankWorkload to keep it simple, or use get_or_create carefully
    
    # 1. Setup Data (Simulate CSVs)
    print("\n1️⃣  Simulating Data Import...")
    
    # Faculty Data
    faculty_data = [
        {'name': 'Dr. Alan Turing', 'email': 'alan@example.com', 'rank': 'Professor', 'faculty_id': 'FAC001'},
        {'name': 'Grace Hopper', 'email': 'grace@example.com', 'rank': 'Assistant Professor', 'faculty_id': 'FAC002'},
    ]
    
    # Subject Data
    subject_data = [
        {'name': 'Algorithms', 'code': 'CS101', 'credits': 4, 'semester': 3, 'year': 2},
        {'name': 'Compilers', 'code': 'CS102', 'credits': 4, 'semester': 3, 'year': 2},
        {'name': 'Lab: Algorithms', 'code': 'CS101L', 'credits': 2, 'semester': 3, 'year': 2, 'is_lab': True, 'lab_duration': 2},
    ]
    
    # Mapping Data
    mapping_data = [
        {'faculty_email': 'alan@example.com', 'subject_name': 'Algorithms', 'is_primary': True},
        {'faculty_email': 'alan@example.com', 'subject_name': 'Lab: Algorithms', 'is_primary': True},
        {'faculty_email': 'grace@example.com', 'subject_name': 'Compilers', 'is_primary': True},
    ]
    
    # Batch Data
    batch_data = [
        {'code': 'CSE-2025-A', 'year': 2, 'section': 'A', 'student_count': 60}
    ]
    
    # Room Data
    room_data = [
        {'code': 'R-101', 'capacity': 60, 'room_type': 'Lecture'},
        {'code': 'LAB-1', 'capacity': 30, 'room_type': 'Lab'},
    ]

    # --- Execute Imports (Using Service Logic directly for speed) ---
    
    from universities.models import University, Course, Department

    # Create University & Course & Department
    uni, _ = University.objects.get_or_create(name="Test Uni", code="TU")
    course, _ = Course.objects.get_or_create(name="B.Tech", code="BTECH", university=uni)
    dept, _ = Department.objects.get_or_create(name="Computer Science", code="CSE", course=course, university=uni)
    print("   ✅ Department Created")

    # Import Faculty (Linked to Dept)
    for f in faculty_data:
        Faculty.objects.get_or_create(email=f['email'], defaults={**f, 'department': dept})
    print("   ✅ Faculty Imported")

    # Import Rooms
    for r in room_data:
        Room.objects.get_or_create(code=r['code'], defaults=r)
    print("   ✅ Rooms Imported")

    # Import Batches (Linked to Dept)
    batches = []
    for b in batch_data:
        batch, _ = Batch.objects.get_or_create(code=b['code'], defaults={**b, 'department': dept, 'course': course})
        batches.append(batch)
    print("   ✅ Batches Imported")

    # Import Subjects & Curriculum
    for s in subject_data:
        sub, _ = Subject.objects.get_or_create(
            name=s['name'], 
            defaults={k:v for k,v in s.items() if k not in ['semester', 'year']}
        )
        # Create Curriculum
        Curriculum.objects.get_or_create(
            course=course,
            year=s['year'],
            semester=s['semester'],
            subject=sub,
            defaults={'credits': s['credits']}
        )
    print("   ✅ Subjects & Curriculum Imported")

    # Import Mappings
    for m in mapping_data:
        f = Faculty.objects.get(email=m['faculty_email'])
        s = Subject.objects.get(name=m['subject_name'])
        FacultySubject.objects.get_or_create(faculty=f, subject=s, defaults={'is_primary': m['is_primary']})
    print("   ✅ Faculty-Subject Mappings Imported")
    
    
    # 2. Verify Workload Settings
    print("\n2️⃣  Verifying Workload Settings...")
    rw = RankWorkload.objects.filter(rank='Professor').first()
    if not rw:
        # Seed if missing (should have been done by previous script, but safe to ensure)
        RankWorkload.objects.create(rank='Professor', min_workload=10, max_workload=14, target_workload=12)
        print("   ⚠️  Seeded missing RankWorkload")
    else:
        print(f"   ✅ Found Workload Setting for Professor: Max {rw.max_workload}h")


    # 3. Generate Timetable
    print("\n3️⃣  Generating Timetable...")
    
    config = {
        'batch_ids': [b.id for b in batches],
        'semester': 3,
        'working_days': ['Mon', 'Tue', 'Wed', 'Thu', 'Fri'],
        'lectures_per_day': 7,
        'special_classes': []
    }
    
    generator = PriorityQueueGenerator(config, owner=None) # owner=None for test
    candidates = generator.generate(num_candidates=1)
    
    if not candidates:
        print("   ❌ Generation Failed: No candidates returned")
        return

    candidate = candidates[0]
    
    if candidate.get('success') is False:
        print(f"   ❌ Pre-validation Failed: {candidate.get('error_type')}")
        for c in candidate.get('conflicts', []):
            print(f"     - {c['type']}: {c['message']}")
        return

    print(f"   ✅ Generation Successful! Score: {candidate['score']}")
    
    if candidate['score'] < 50:
        print("\n   ⚠️  Low Score! Debugging Report:")
        print(f"   Unfulfilled Constraints: {candidate['report']['unfulfilled']}")
        for u in candidate['report']['details']['unfulfilled_list']:
            print(f"     - {u['type']}: {u['reason']} (ID: {u['id']})")
    
    
    # 4. Verify Assignments
    print("\n4️⃣  Verifying Assignments...")
    
    # Check if Alan Turing is teaching Algorithms
    alan = Faculty.objects.get(email='alan@example.com')
    algo = Subject.objects.get(name='Algorithms')
    
    found_assignment = False
    batch_grid = candidate['grids']['batch'][batches[0].id]
    
    for day in config['working_days']:
        for period in range(1, 8):
            cell = batch_grid.get_assignment(day, period)
            if cell and not cell.get('is_recess') and not cell.get('is_break'):
                if cell['teacher'].id == alan.id and cell['subject'].id == algo.id:
                    found_assignment = True
                    print(f"   ✅ Verified: {alan.name} is teaching {algo.name} on {day} Period {period}")
                    break
        if found_assignment: break
        
    if not found_assignment:
        print(f"   ❌ Failed: {alan.name} was NOT assigned to {algo.name}")
    
    print("\n🎉 E2E Verification Complete!")

if __name__ == "__main__":
    try:
        run_e2e_test()
    except Exception as e:
        print(f"\n❌ Test Failed with Error: {e}")
        import traceback
        traceback.print_exc()
