import os
import sys
import django
import random

# Setup Django
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "edugrid_backend.settings")
django.setup()
from django.conf import settings
print(f"DEBUG: Using Database: {settings.DATABASES['default']['NAME']}")

from subjects.models import Subject, ElectiveGroup
from students.models import Student, StudentElective
from batches.models import Batch
from accounts.models import User
from faculty.models import Faculty, FacultySubject
from rooms.models import Room
from universities.models import University, Department, Course
from curriculum.models import Curriculum
from timetables.priority_queue_generator import PriorityQueueGenerator

def run():
    print("Seeding Electives Demo Data...")
    
    # 1. Get/Create University & Department
    uni = University.objects.first() or University.objects.create(name="Demo University", code="DEMO")
    
    # 1.5 Create Course
    course, _ = Course.objects.get_or_create(
        code="BTECH-CSE-DEMO", 
        university=uni, 
        defaults={'name': 'B.Tech Computer Science Demo'}
    )
    
    dept = Department.objects.first() or Department.objects.create(name="Computer Science", code="CSE", university=uni)
    dept.course = course
    dept.save()
    
    # 2. Get/Create Batch
    batch, _ = Batch.objects.get_or_create(
        code="CSE-2025-Demo",
        defaults={
            'department': dept,
            'course': course,
            'university': uni,
            'year': 3,
            'section': 'A',
            'student_count': 60,
            'program': 'B.Tech'
        }
    )
    # Ensure course is set (if batch already existed)
    batch.course = course
    batch.save()
    print(f"Using Batch: {batch} (Course: {batch.course})")

    # 3. Create Elective Group (Basket 1)
    e_group, _ = ElectiveGroup.objects.get_or_create(
        basket_id=1,
        defaults={
            'name': 'AI Specialization',
            'parallel_scheduling': True
        }
    )
    print(f"Elective Group: {e_group}")

    # 4. Create Subjects
    subjects_data = [
        {'name': 'Deep Learning', 'code': 'CSE-EL-01', 'is_elective': True, 'basket_id': 1},
        {'name': 'Natural Language Processing', 'code': 'CSE-EL-02', 'is_elective': True, 'basket_id': 1},
        {'name': 'Computer Vision', 'code': 'CSE-EL-03', 'is_elective': True, 'basket_id': 1},
    ]
    
    electives = []
    for s_data in subjects_data:
        sub, created = Subject.objects.get_or_create(
            name=s_data['name'],
            defaults={
                'code': s_data['code'],
                'is_elective': True,
                'basket_id': 1,
                'university': uni,
                'department': dept,
                'max_capacity': 30,
                'credits': 3,
                'lectures_per_week': 3
            }
        )
        if not created:
             sub.is_elective = True
             sub.basket_id = 1
             sub.save()
        electives.append(sub)
        print(f"Subject: {sub.name}")
        
        # Add to Curriculum
        Curriculum.objects.get_or_create(
            course=course,
            year=3,
            semester=1,
            subject=sub,
            defaults={'is_core': False, 'credits': 3}
        )

    # 5. Create Teachers
    for i, sub in enumerate(electives):
        fname = f"Dr. Elective {i+1}"
        faculty, _ = Faculty.objects.get_or_create(
            email=f"elective{i+1}@demo.com",
            defaults={
                'name': fname,
                'faculty_id': f"FAC-EL-{i+1}",
                'department': dept,
                'rank': 'Professor'
            }
        )
        FacultySubject.objects.get_or_create(faculty=faculty, subject=sub, defaults={'is_primary':True})
        print(f"Teacher: {faculty.name} -> {sub.name}")

    # 6. Create Students & Assign Electives
    print("Creating Students...")
    for i in range(1, 41): # 40 students
        student, _ = Student.objects.get_or_create(
            student_id=f"ST-{202500+i}",
            defaults={
                'name': f"Student {i}",
                'email': f"student{i}@demo.com",
                'batch': batch,
                'university': uni
            }
        )
        
        # Clean existing choices for this basket
        StudentElective.objects.filter(student=student, basket_id=1).delete()

        # Randomly assign one elective
        chosen_sub = random.choice(electives)
        
        StudentElective.objects.create(
            student=student,
            basket_id=1,
            subject=chosen_sub
        )
    
    # 7. Ensure Rooms exist
    rooms = []
    for i in range(1, 6):
        r, _ = Room.objects.get_or_create(
            code=f"R-{100+i}",
            defaults={
                'capacity': 60,
                'room_type': 'Lecture',
                'university': uni,
                'department': dept
            }
        )
        rooms.append(r)

    print("--- Verifying Generation ---")
    # Run Generator
    owner = User.objects.first() # Assume admin exists
    if not owner:
        print("No user found, creating dummy admin")
        owner = User.objects.create(username='admin_test', email='admin@test.com')

    config = {
        'working_days': ['Mon', 'Tue', 'Wed', 'Thu', 'Fri'],
        'lectures_per_day': 6,
        'semester': 1,
        'batch_ids': [batch.id]
    }
    
    generator = PriorityQueueGenerator(
        config=config,
        owner=owner
    )
    
    print("Generating...")
    # Generate
    try:
        candidates = generator.generate(num_candidates=1)
        if candidates:
            print(f"Generation Successful! Score: {candidates[0]['score']}")
            
            # Analyze grid for electives
            # Structure: candidates[0]['grids']['batch'][batch_id].grid
            batch_grid_obj = candidates[0]['grids']['batch'][batch.id]
            grid = batch_grid_obj.grid # (day, period) -> List[Dict]
            
            elective_slots = []
            for (day, period), assignments in grid.items():
                if not assignments: continue
                electives_in_slot = [a for a in assignments if a.get('is_elective')]
                if electives_in_slot:
                    print(f"Slot {day} P{period}: Found {len(electives_in_slot)} electives")
                    for e in electives_in_slot:
                        print(f"  - {e['subject'].name} (Teacher: {e['teacher'].name}, Room: {e['room'].code})")
                    elective_slots.append(electives_in_slot)
            
            if len(elective_slots) > 0:
                print("VERIFICATION PASSED: Electives are scheduled.")
                # Verify parallel
                # Check if all electives in basket 1 appear together in at least some slots
                # Actually, simplified check: do we have slots with > 1 elective?
                parallel_slots = [s for s in elective_slots if len(s) > 1]
                if parallel_slots:
                    print(f"VERIFICATION PASSED: Parallel scheduling detected in {len(parallel_slots)} slots.")
                else:
                    print("VERIFICATION WARNING: Electives scheduled but not in parallel (might be due to constraints or small sample).")
            else:
                print("VERIFICATION FAILED: No electives scheduled.")
                # print("Constraints Report:", candidates[0]['report']['details']['unfulfilled_list'])
                print("Constraints Summary: ", candidates[0]['report']['unfulfilled'])

        else:
            print("Generation Failed (No candidates).")
            print("Pre-validation Errors:", getattr(generator, 'pre_validation_errors', 'Unknown'))
            print("Constraints:", generator.constraints.get_report()['details']['unfulfilled_list'] if hasattr(generator, 'constraints') else 'None')
            
    except Exception as e:
        import traceback
        traceback.print_exc()
        print(f"Generation Error: {e}")

if __name__ == "__main__":
    run()
