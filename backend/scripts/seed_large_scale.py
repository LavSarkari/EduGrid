"""
Large Scale Seed Script for EduGrid (Demo Version)
Generates THOUSANDS of records to verify system performance and "Show Time" features.
"""
import os, sys, django, random
from datetime import datetime

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'edugrid_backend.settings')
django.setup()

from django.contrib.auth import get_user_model
from django.db import transaction
from universities.models import University, Course, Department
from batches.models import Batch
from subjects.models import Subject
from rooms.models import Room
from faculty.models import Faculty, FacultySubject, FacultyWorkloadConstraints
from curriculum.models import Curriculum
from students.models import Student, StudentElective
from timetables.models import Timetable, TimetableCell

User = get_user_model()

# --- CONSTANTS & DATA LISTS ---

FIRST_NAMES = [
    "Aarav", "Vivaan", "Aditya", "Vihaan", "Arjun", "Sai", "Reyansh", "Ayaan", "Krishna", "Ishaan",
    "Shaurya", "Atharv", "Advik", "Pranav", "Advaith", "Aaryan", "Dhruv", "Kabir", "Ritvik", "Gautam",
    "Anaya", "Saanvi", "Myra", "Kiara", "Aadhya", "Pari", "Diya", "Siya", "Riya", "Ananya",
    "Eva", "Shanaya", "Nyra", "Ojasvini", "Zara", "Kyra", "Aamyra", "Navya", "Aarohi", "Amaira",
    "Dr. Rajesh", "Dr. Amit", "Dr. Suresh", "Dr. Dinesh", "Dr. Mahesh", "Dr. Ramesh", "Dr. Sanjay",
    "Prof. Sunita", "Prof. Anita", "Prof. Kavita", "Prof. Savita", "Prof. Geeta", "Prof. Seema"
]

LAST_NAMES = [
    "Sharma", "Verma", "Gupta", "Singh", "Kumar", "Mishra", "Yadav", "Tripathi", "Patel", "Mehta",
    "Jain", "Saxena", "Agarwal", "Reddy", "Nair", "Iyer", "Rao", "Chauhan", "Thakur", "Pandey",
    "Tiwari", "Dubey", "Joshi", "Bhatia", "Malhotra", "Kapoor", "Khanna", "Chopra", "Das", "Bose"
]

DEPARTMENTS = [
    {"name": "Computer Science & Engineering", "code": "CSE", "subjects_prefix": "CS"},
    {"name": "Electronics & Communication", "code": "ECE", "subjects_prefix": "EC"},
    {"name": "Mechanical Engineering", "code": "ME", "subjects_prefix": "ME"},
    {"name": "Civil Engineering", "code": "CE", "subjects_prefix": "CE"},
    {"name": "Information Technology", "code": "IT", "subjects_prefix": "IT"},
    {"name": "Business Administration", "code": "MBA", "subjects_prefix": "MBA"},
]

SUBJECT_SUFFIXES = [
    "Fundamentals", "Advanced", "Systems", "Design", "Analysis", "Architecture", "Engineering",
    "Lab", "Workshop", "Project", "Seminar", "Theory", "Applications", "Management", "Principles"
]

# Universal Electives (Basket 99)
OPEN_ELECTIVES = [
    {"name": "Introduction to Psychology", "code": "OE-PSY", "credits": 3},
    {"name": "Spanish Language", "code": "OE-SPA", "credits": 3},
    {"name": "Digital Photography", "code": "OE-PHO", "credits": 3},
    {"name": "Financial Literacy", "code": "OE-FIN", "credits": 3},
]

# --- HELPER FUNCTIONS ---

def generate_name():
    return f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}"

def generate_email(name, dept_code):
    clean_name = name.lower().replace("dr. ", "").replace("prof. ", "").replace(" ", ".")
    return f"{clean_name}.{dept_code.lower()}@iet.edu"

print("\n" + "="*80)
print("🚀 EDUGRID - LARGE SCALE DATA SEEDER (SHOW TIME EDITION)")
print("="*80)

@transaction.atomic
def seed_large_scale():
    print("\n🗑️  WIPING DATABASE...")
    TimetableCell.objects.all().delete()
    Timetable.objects.all().delete()
    StudentElective.objects.all().delete()
    Student.objects.all().delete()
    Curriculum.objects.all().delete()
    FacultySubject.objects.all().delete()
    FacultyWorkloadConstraints.objects.all().delete()
    Faculty.objects.all().delete()
    Room.objects.all().delete()
    Batch.objects.all().delete()
    Subject.objects.all().delete()
    Department.objects.all().delete()
    Course.objects.all().delete()
    User.objects.filter(role__in=['hod', 'teacher', 'university_admin']).delete()
    University.objects.all().delete()
    print("   ✅ Database cleared")

    # 1. UNIVERSITY
    print("\n🏛️  Creating University...")
    uni = University.objects.create(
        name="Institute of Engineering & Technology",
        code="IET",
        address="Knowledge Park II, Greater Noida, UP",
    )
    
    # 2. ADMIN
    admin = User.objects.create(
        email='admin@iet.edu', username='admin', first_name='System', last_name='Admin', role='university_admin', university=uni
    )
    admin.set_password('admin123')
    admin.save()
    print(f"   ✅ Admin Created: admin@iet.edu")

    # 3. COURSES
    btech = Course.objects.create(name="B.Tech", code="BTECH", duration_years=4, university=uni)
    mba = Course.objects.create(name="MBA", code="MBA", duration_years=2, university=uni)
    
    # 4. DEPARTMENTS & HODs
    print(f"\n🏢 Creating {len(DEPARTMENTS)} Departments...")
    dept_objects = {}
    
    for dept_data in DEPARTMENTS:
        hod_email = f"hod.{dept_data['code'].lower()}@iet.edu"
        hod_user = User.objects.create(
            email=hod_email, username=f"hod_{dept_data['code'].lower()}",
            first_name=f"HOD", last_name=dept_data['code'], role='hod', university=uni,
            onboarding_completed=True # FIX: Prevent onboarding redirection
        )
        hod_user.set_password('admin123')
        hod_user.save()
        
        dept = Department.objects.create(
            name=dept_data['name'], code=dept_data['code'],
            university=uni, course=mba if dept_data['code'] == 'MBA' else btech,
            hod=hod_user
        )
        dept_objects[dept_data['code']] = dept
        print(f"   ✅ {dept.name} (HoD: {hod_email})")

    # 5. ROOMS (Volume!)
    print("\n🚪 Creating 150+ Rooms...")
    room_types = ["Lecture", "Lab", "Seminar"]
    blocks = ["A", "B", "C", "D"]
    created_rooms = []
    
    for block in blocks:
        for floor in range(1, 4): # 3 floors
            for num in range(1, 15): # 14 rooms per floor
                code = f"{block}-{floor}{num:02d}"
                # 30% Labs, 60% Lecture, 10% Seminar
                r_rand = random.random()
                if r_rand < 0.3: r_type = "Lab"
                elif r_rand < 0.9: r_type = "Lecture"
                else: r_type = "Seminar"
                
                capacity = 60 if r_type == "Lecture" else (30 if r_type == "Lab" else 100)
                
                room = Room.objects.create(
                    code=code, room_type=r_type, capacity=capacity, university=uni,
                    # Assign labs to random depts for coloring logic
                    department=random.choice(list(dept_objects.values())) if r_type == "Lab" else None
                )
                created_rooms.append(room)
    print(f"   ✅ Created {len(created_rooms)} rooms.")

    # 6. FACULTY (Volume!)
    print("\n👨‍🏫 Creating 300+ Faculty Members...")
    faculty_objects = []
    
    for dept_code, dept in dept_objects.items():
        # ~50 faculty per department
        for i in range(50):
            fake_name = generate_name()
            email = generate_email(fake_name + str(i), dept_code)
            
            t_user = User.objects.create(
                email=email, username=email.split('@')[0], 
                first_name=fake_name.split()[0], last_name=fake_name.split()[-1],
                role='teacher', university=uni,
                onboarding_completed=True # FIX: Good practice to set for all
            )
            t_user.set_password('admin123')
            t_user.save()
            
            rank = random.choice(['Professor', 'Associate Professor', 'Assistant Professor', 'Lecturer'])
            fac = Faculty.objects.create(
                user=t_user, faculty_id=f"FAC-{dept_code}-{i+1:03d}",
                name=fake_name, email=email, department=dept, rank=rank
            )
            faculty_objects.append(fac)
            
            # Default Workload
            FacultyWorkloadConstraints.objects.create(faculty=fac, max_hours_per_week=18, max_hours_per_day=4)

    print(f"   ✅ Created {len(faculty_objects)} faculty members.")

    # 7. SUBJECTS & CURRICULUM (Volume!)
    print("\n📚 Creating Subjects & Mapping Curriculum...")
    all_subjects = []
    
    for dept_code, dept in dept_objects.items():
        # Generate subjects for 8 semesters (or 4 for MBA)
        num_sems = 4 if dept_code == 'MBA' else 8
        
        for sem in range(1, num_sems + 1):
            year = (sem + 1) // 2
            semester_in_year = 1 if sem % 2 != 0 else 2
            
            # Create 5 Theory + 2 Labs per semester
            for i in range(1, 6): # Theory
                s_code = f"{dept_code}-{sem}0{i}"
                suffix = random.choice(SUBJECT_SUFFIXES)
                s_name = f"{dept_code} {suffix} {s_code}" # Include code in name to guarantee uniqueness
                
                # Use get_or_create to be safe against any weird edge cases
                sub, created = Subject.objects.get_or_create(
                    code=s_code, university=uni,
                    defaults={
                        'name': s_name, 'department': dept,
                        'credits': 4, 'lectures_per_week': 4, 'is_lab': False
                    }
                )
                all_subjects.append(sub)
                
                # Add to Curriculum
                Curriculum.objects.get_or_create(
                    course=dept.course, subject=sub, year=year, semester=semester_in_year, is_core=True
                )
                
            for i in range(1, 3): # Labs
                s_code = f"{dept_code}-L{sem}0{i}"
                s_name = f"{dept_code} Lab {s_code}"
                
                sub, created = Subject.objects.get_or_create(
                    code=s_code, university=uni,
                    defaults={
                        'name': s_name, 'department': dept,
                        'credits': 2, 'lectures_per_week': 2, 'is_lab': True, 'lab_duration': 2
                    }
                )
                all_subjects.append(sub)
                
                # Add to Curriculum
                Curriculum.objects.get_or_create(
                    course=dept.course, subject=sub, year=year, semester=semester_in_year, is_core=True
                )

    # 8. BATCHES (Volume!)
    print("\n👥 Creating Batches & Students...")
    batches = []
    students = []
    
    for dept_code, dept in dept_objects.items():
        num_years = 2 if dept_code == 'MBA' else 4
        
        for year in range(1, num_years + 1):
            for section in ['A', 'B']:
                batch = Batch.objects.create(
                    code=f"{dept_code}-{year}{section}",
                    year=year, section=section,
                    program=dept.course.name,
                    department=dept, course=dept.course, university=uni,
                    student_count=60
                )
                batches.append(batch)
                
                # Create demo students for this batch (for electives)
                # Just 5 students per batch to keep DB size managed but usable
                for s_i in range(5):
                    stu = Student.objects.create(
                        name=generate_name(),
                        student_id=f"STU-{batch.code}-{s_i+1:03d}",
                        email=f"stu.{batch.code.lower()}.{s_i+1}@iet.edu",
                        batch=batch, university=uni
                    )
                    students.append(stu)
    
    print(f"   ✅ Created {len(batches)} batches and {len(students)} students.")

    # --- SCENARIO 1: FACULTY-SUBJECT MAPPING (Randomized Expertise) ---
    print("\n🧠 Mapping Faculty Expertise...")
    for sub in all_subjects:
        # Find faculty in same department
        dept_fac = [f for f in faculty_objects if f.department == sub.department]
        if dept_fac:
            # Assign 2 random faculty per subject
            assigned = random.sample(dept_fac, min(len(dept_fac), 2))
            for f in assigned:
                FacultySubject.objects.create(faculty=f, subject=sub)
            
            # Also set legacy subject string for backup
            for f in assigned:
                f.subject = sub.name
                f.save()

    # --- SCENARIO 2: THE "DOUBLE BOOKING" (Conflict Demo) ---
    print("\n💥 Setting up SCENARIO: Conflict Demo...")
    conflict_batch = batches[0] # First batch (e.g., CSE-1A)
    conflict_teacher = Faculty.objects.filter(department=dept_objects['CSE']).first()
    conflict_room_1 = created_rooms[0]
    conflict_room_2 = created_rooms[1]
    
    # Create a Draft Timetable
    draft_tt = Timetable.objects.create(
        batch=conflict_batch, semester=1, status='DRAFT', 
        title="Double Booking Demo Draft", owner=admin, quality_score=50.0
    )
    
    # Insert Conflict: Same Teacher, Same Time, Diff Rooms
    TimetableCell.objects.create(
        timetable=draft_tt, day='Mon', period=1,
        faculty=conflict_teacher, room=conflict_room_1, 
        subject_name="Conflict Class 1"
    )
    TimetableCell.objects.create(
        timetable=draft_tt, day='Mon', period=1,
        faculty=conflict_teacher, room=conflict_room_2, # CONFLICT!
        subject_name="Conflict Class 2"
    )
    print("   ✅ Created Draft with intentional Teacher Conflict (Mon P1)")

    # --- SCENARIO 3: UNIVERSAL OPEN ELECTIVES (The "Any Student" Demo) ---
    print("\n🌍 Setting up SCENARIO: Universal Open Electives (Basket 99)...")
    
    # Create Open Elective Subjects
    oe_subjects = []
    for oe in OPEN_ELECTIVES:
        s = Subject.objects.create(
            name=oe['name'], code=oe['code'], credits=oe['credits'],
            university=uni, is_elective=True, basket_id=99, max_capacity=200
        )
        oe_subjects.append(s)
        
        # Assign random faculty (from MBA or Humanities if checking dept, otherwise random)
        # We'll just assign random faculty from ANY dept to show versatility
        f = random.choice(faculty_objects)
        FacultySubject.objects.create(faculty=f, subject=s)
    
    # Assign Students to these Electives (Cross-Department)
    # Pick students from CSE-2A and ME-2A (if exist)
    target_batches = [b for b in batches if b.year == 2 and b.department.code in ['CSE', 'ME']]
    
    for batch in target_batches:
        batch_students = Student.objects.filter(batch=batch)
        for stu in batch_students:
            # Randomly pick one OE
            chosen_oe = random.choice(oe_subjects)
            StudentElective.objects.create(
                student=stu, subject=chosen_oe, basket_id=99
            )
    print(f"   ✅ Assigned Open Electives to {len(target_batches)} batches.")

    # --- SCENARIO 4: OVERLOADED TEACHER (Analytics Demo) ---
    print("\n🔥 Setting up SCENARIO: Overloaded Teacher...")
    if len(faculty_objects) > 1:
        prof_workhorse = faculty_objects[1] # Different from conflict teacher
        prof_workhorse.name = "Prof. Workhorse"
        prof_workhorse.save()
        
        # Reduce constraints to make it easy to overload
        FacultyWorkloadConstraints.objects.filter(faculty=prof_workhorse).update(max_hours_per_week=5) 
        
        # We don't need to pre-schedule; just lowering the limit ensures that 
        # when we generate a timetable involving him, he will flag red quickly.
        print(f"   ✅ {prof_workhorse.name} set with low max_hours (5/week) to trigger alerts.")

    print("\n" + "="*80)
    print("✅ SEEDING COMPLETE! READY FOR DEMO.")
    print(f"   👉 Admin: admin@iet.edu / admin123")
    print(f"   👉 HODs: hod.cse@iet.edu, hod.me@iet.edu ... / admin123")
    print("="*80)

if __name__ == '__main__':
    try:
        seed_large_scale()
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
