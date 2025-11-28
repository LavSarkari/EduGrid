"""
Comprehensive Seed Script for EduGrid
Creates realistic demo data with extensive subjects, teachers, and batches
Based on seed_via_api.py data but using direct ORM for speed
"""
import os, sys, django

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'edugrid_backend.settings')
django.setup()

from django.contrib.auth import get_user_model
from django.db import transaction
from universities.models import University, Course, Department
from batches.models import Batch
from subjects.models import Subject
from rooms.models import Room
from faculty.models import Faculty, FacultySubject
from curriculum.models import Curriculum

User = get_user_model()

# B.Tech CSE Subjects (All 8 Semesters)
BTECH_CSE_SUBJECTS = {
    1: [
        {'code': 'KAS101', 'name': 'Engineering Mathematics-I', 'credits': 4, 'lectures': 4, 'is_lab': False},
        {'code': 'KAS102', 'name': 'Engineering Physics', 'credits': 4, 'lectures': 3, 'is_lab': False},
        {'code': 'KAS103', 'name': 'Engineering Chemistry', 'credits': 4, 'lectures': 3, 'is_lab': False},
        {'code': 'KES101', 'name': 'Basics of Electrical Engineering', 'credits': 3, 'lectures': 3, 'is_lab': False},
        {'code': 'KAS104', 'name': 'Physics Lab', 'credits': 2, 'lectures': 2, 'is_lab': True, 'lab_duration': 2},
        {'code': 'KAS105', 'name': 'Chemistry Lab', 'credits': 2, 'lectures': 2, 'is_lab': True, 'lab_duration': 2},
    ],
    2: [
        {'code': 'KAS201', 'name': 'Engineering Mathematics-II', 'credits': 4, 'lectures': 4, 'is_lab': False},
        {'code': 'KAS202', 'name': 'Engineering Graphics', 'credits': 4, 'lectures': 2, 'is_lab': False},
        {'code': 'KES201', 'name': 'Basic Electronics Engineering', 'credits': 3, 'lectures': 3, 'is_lab': False},
        {'code': 'KCS201', 'name': 'Programming for Problem Solving', 'credits': 3, 'lectures': 3, 'is_lab': False},
        {'code': 'KAS203', 'name': 'Graphics Lab', 'credits': 2, 'lectures': 2, 'is_lab': True, 'lab_duration': 2},
        {'code': 'KCS202', 'name': 'Programming Lab', 'credits': 2, 'lectures': 2, 'is_lab': True, 'lab_duration': 2},
    ],
}

# BCA Subjects (All 6 Semesters)
BCA_SUBJECTS = {
    1: [
        {'code': 'BCA101', 'name': 'Computer Fundamentals', 'credits': 4, 'lectures': 4, 'is_lab': False},
        {'code': 'BCA102', 'name': 'Programming in C', 'credits': 4, 'lectures': 3, 'is_lab': False},
        {'code': 'BCA103', 'name': 'Digital Electronics', 'credits': 3, 'lectures': 3, 'is_lab': False},
        {'code': 'BCA104', 'name': 'Mathematics-I', 'credits': 4, 'lectures': 4, 'is_lab': False},
        {'code': 'BCA105', 'name': 'C Programming Lab', 'credits': 2, 'lectures': 2, 'is_lab': True, 'lab_duration': 2},
    ],
    2: [
        {'code': 'BCA201', 'name': 'Data Structures', 'credits': 4, 'lectures': 3, 'is_lab': False},
        {'code': 'BCA202', 'name': 'Database Management', 'credits': 4, 'lectures': 3, 'is_lab': False},
        {'code': 'BCA203', 'name': 'Web Technologies', 'credits': 3, 'lectures': 3, 'is_lab': False},
        {'code': 'BCA204', 'name': 'Mathematics-II', 'credits': 4, 'lectures': 4, 'is_lab': False},
        {'code': 'BCA205', 'name': 'Database Lab', 'credits': 2, 'lectures': 2, 'is_lab': True, 'lab_duration': 2},
        {'code': 'BCA206', 'name': 'Web Technologies Lab', 'credits': 2, 'lectures': 2, 'is_lab': True, 'lab_duration': 2},
    ],
}

# Teachers Data
TEACHERS = {
    'CSE': [
        {'name': 'Dr. Rajesh Kumar', 'email': 'rajesh.kumar@smslucknow.ac.in', 'rank': 'Professor'},
        {'name': 'Dr. Priya Sharma', 'email': 'priya.sharma@smslucknow.ac.in', 'rank': 'Associate Professor'},
        {'name': 'Prof. Amit Singh', 'email': 'amit.singh@smslucknow.ac.in', 'rank': 'Assistant Professor'},
        {'name': 'Dr. Sneha Verma', 'email': 'sneha.verma@smslucknow.ac.in', 'rank': 'Assistant Professor'},
        {'name': 'Prof. Rahul Gupta', 'email': 'rahul.gupta@smslucknow.ac.in', 'rank': 'Lecturer'},
        {'name': 'Dr. Anita Yadav', 'email': 'anita.yadav@smslucknow.ac.in', 'rank': 'Associate Professor'},
        {'name': 'Prof. Vikram Malhotra', 'email': 'vikram.m@smslucknow.ac.in', 'rank': 'Lecturer'},
        {'name': 'Dr. Kavita Jain', 'email': 'kavita.jain@smslucknow.ac.in', 'rank': 'Assistant Professor'},
        {'name': 'Prof. Suresh Tiwari', 'email': 'suresh.tiwari@smslucknow.ac.in', 'rank': 'Lecturer'},
        {'name': 'Dr. Pooja Saxena', 'email': 'pooja.saxena@smslucknow.ac.in', 'rank': 'Associate Professor'},
        {'name': 'Prof. Arjun Mehta', 'email': 'arjun.mehta@smslucknow.ac.in', 'rank': 'Assistant Professor'},
        {'name': 'Dr. Neha Gupta', 'email': 'neha.gupta@smslucknow.ac.in', 'rank': 'Associate Professor'},
        {'name': 'Prof. Sanjay Verma', 'email': 'sanjay.verma@smslucknow.ac.in', 'rank': 'Lecturer'},
        {'name': 'Dr. Ritu Singh', 'email': 'ritu.singh@smslucknow.ac.in', 'rank': 'Assistant Professor'},
        {'name': 'Prof. Deepak Kumar', 'email': 'deepak.kumar@smslucknow.ac.in', 'rank': 'Lecturer'},
    ],
    'BCA': [
        {'name': 'Prof. Sunita Patel', 'email': 'sunita.patel@smslucknow.ac.in', 'rank': 'Lecturer'},
        {'name': 'Dr. Manoj Tripathi', 'email': 'manoj.tripathi@smslucknow.ac.in', 'rank': 'Assistant Professor'},
        {'name': 'Prof. Anjali Mishra', 'email': 'anjali.mishra@smslucknow.ac.in', 'rank': 'Lecturer'},
        {'name': 'Dr. Vikas Sharma', 'email': 'vikas.sharma@smslucknow.ac.in', 'rank': 'Associate Professor'},
        {'name': 'Prof. Nisha Gupta', 'email': 'nisha.gupta@smslucknow.ac.in', 'rank': 'Lecturer'},
        {'name': 'Dr. Saurabh Singh', 'email': 'saurabh.singh@smslucknow.ac.in', 'rank': 'Assistant Professor'},
    ],
}

print("\n" + "="*70)
print("📚 EDUGRID - COMPREHENSIVE DATA SEEDER (ENHANCED)")
print("="*70)

@transaction.atomic
def seed_all_data():
    """Seed comprehensive realistic data"""
    
    print("\n🗑️  Clearing existing data...")
    Curriculum.objects.all().delete()
    FacultySubject.objects.all().delete()
    Faculty.objects.all().delete()
    Room.objects.all().delete()
    Batch.objects.all().delete()
    Subject.objects.all().delete()
    Department.objects.all().delete()
    Course.objects.all().delete()
    User.objects.filter(role__in=['hod', 'teacher']).delete()
    University.objects.all().delete()
    print("   ✅ Database cleared")
    
    # 1. CREATE UNIVERSITY
    print("\n🏛️  Creating University...")
    uni = University.objects.create(
        name="School of Management Sciences Lucknow",
        code="SMSL",
        address="Rajesultanpur, Aliganj, Lucknow, Uttar Pradesh 226030",
        contact_email="info@smslucknow.ac.in",
        contact_phone="+91-522-4007756"
    )
    print(f"   ✅ {uni.name}")
    
    # 2. CREATE ADMIN
    print("\n👤 Creating Admin...")
    admin = User.objects.create(
        email='admin@smslucknow.ac.in',
        username='admin',
        first_name='System',
        last_name='Administrator',
        role='university_admin',
        university=uni
    )
    admin.set_password('admin123')
    admin.save()
    print(f"   ✅ Admin: {admin.email}")
    
    # 3. CREATE COURSES
    print("\n📖 Creating Courses...")
    btech = Course.objects.create(
        name="Bachelor of Technology",
        code="BTECH",
        duration_years=4,
        university=uni,
        description="AKTU Affiliated B.Tech Program"
    )
    print(f"   ✅ {btech.name}")
    
    bca = Course.objects.create(
        name="Bachelor of Computer Applications",
        code="BCA",
        duration_years=3,
        university=uni,
        description="Professional BCA Program"
    )
    print(f"   ✅ {bca.name}")
    
    # 4. CREATE DEPARTMENTS WITH HODs
    print("\n🏢 Creating Departments with HoDs...")
    
    # CSE Department
    hod_cse = User.objects.create(
        email='hod.cse@smslucknow.ac.in',
        username='hod_cse',
        first_name='Dr. Rakesh',
        last_name='Agarwal',
        role='hod',
        university=uni,
        onboarding_completed=True
    )
    hod_cse.set_password('HodPassword123!')
    hod_cse.save()
    
    dept_cse = Department.objects.create(
        name="Computer Science & Engineering",
        code="CSE",
        university=uni,
        course=btech,
        hod=hod_cse
    )
    print(f"   ✅ {dept_cse.code} - HoD: {hod_cse.first_name} {hod_cse.last_name}")
    
    # BCA Department
    hod_bca = User.objects.create(
        email='hod.bca@smslucknow.ac.in',
        username='hod_bca',
        first_name='Prof. Meera',
        last_name='Singh',
        role='hod',
        university=uni,
        onboarding_completed=True
    )
    hod_bca.set_password('HodPassword123!')
    hod_bca.save()
    
    dept_bca = Department.objects.create(
        name="Computer Applications",
        code="BCA",
        university=uni,
        course=bca,
        hod=hod_bca
    )
    print(f"   ✅ {dept_bca.code} - HoD: {hod_bca.first_name} {hod_bca.last_name}")
    
    # 5. CREATE BATCHES (Multiple Years)
    print("\n👥 Creating Batches...")
    batches = []
    
    # CSE Batches - Year 1
    for section in ['A', 'B', 'C', 'D']:
        batch = Batch.objects.create(
            code=f"CSE-{section}",
            year=1,
            section=section,
            program="B.Tech CSE",
            department=dept_cse,
            course=btech,
            university=uni,
            student_count=60
        )
        batches.append(batch)
        print(f"   ✅ {batch.code} Year 1 (60 students)")
    
    # CSE Batches - Year 2
    for section in ['A', 'B']:
        batch = Batch.objects.create(
            code=f"CSE2-{section}",
            year=2,
            section=section,
            program="B.Tech CSE",
            department=dept_cse,
            course=btech,
            university=uni,
            student_count=58
        )
        batches.append(batch)
        print(f"   ✅ CSE2-{section} Year 2 (58 students)")
    
    # BCA Batches - Year 1
    for section in ['A', 'B', 'C']:
        batch = Batch.objects.create(
            code=f"BCA-{section}",
            year=1,
            section=section,
            program="BCA",
            department=dept_bca,
            course=bca,
            university=uni,
            student_count=50
        )
        batches.append(batch)
        print(f"   ✅ {batch.code} Year 1 (50 students)")
    
    # BCA Batches - Year 2
    for section in ['A', 'B']:
        batch = Batch.objects.create(
            code=f"BCA2-{section}",
            year=2,
            section=section,
            program="BCA",
            department=dept_bca,
            course=bca,
            university=uni,
            student_count=48
        )
        batches.append(batch)
        print(f"   ✅ BCA2-{section} Year 2 (48 students)")
    
    # 6. CREATE SUBJECTS
    print("\n📚 Creating Subjects...")
    subjects_map = {}
    
    # B.Tech CSE Subjects
    for sem, subjects in BTECH_CSE_SUBJECTS.items():
        for s in subjects:
            subj = Subject.objects.create(
                code=s['code'],
                name=s['name'],
                credits=s['credits'],
                lectures_per_week=s['lectures'],
                is_lab=s['is_lab'],
                lab_duration=s.get('lab_duration', 0),
                university=uni
            )
            subjects_map[s['code']] = subj
            print(f"   ✅ {s['code']}: {s['name']}")
    
    # BCA Subjects
    for sem, subjects in BCA_SUBJECTS.items():
        for s in subjects:
            subj = Subject.objects.create(
                code=s['code'],
                name=s['name'],
                credits=s['credits'],
                lectures_per_week=s['lectures'],
                is_lab=s['is_lab'],
                lab_duration=s.get('lab_duration', 0),
                university=uni
            )
            subjects_map[s['code']] = subj
            print(f"   ✅ {s['code']}: {s['name']}")
    
    # 7. CREATE ROOMS (With Realistic Names)
    print("\n🚪 Creating Rooms...")
    rooms_data = [
        # Lecture Halls
        ("LH-101", "Lecture Hall 101", "Lecture", 80),
        ("LH-102", "Lecture Hall 102", "Lecture", 80),
        ("LH-201", "Lecture Hall 201", "Lecture", 70),
        ("LH-202", "Lecture Hall 202", "Lecture", 70),
        # Classrooms
        ("CR-01", "Classroom 01", "Lecture", 60),
        ("CR-02", "Classroom 02", "Lecture", 60),
        ("CR-03", "Classroom 03", "Lecture", 60),
        ("CR-04", "Classroom 04", "Lecture", 60),
        # CSE Labs
        ("CSE-LAB1", "Programming Lab 1", "Lab", 30),
        ("CSE-LAB2", "Programming Lab 2", "Lab", 30),
        ("CSE-LAB3", "Data Structures Lab", "Lab", 30),
        # BCA Labs
        ("BCA-LAB1", "BCA Computer Lab 1", "Lab", 30),
        ("BCA-LAB2", "BCA Computer Lab 2", "Lab", 30),
        # Physics/Chemistry Labs
        ("PHY-LAB", "Physics Laboratory", "Lab", 25),
        ("CHEM-LAB", "Chemistry Laboratory", "Lab", 25),
        # Seminar Rooms
        ("SEM-01", "Seminar Room 1", "Seminar", 40),
        ("SEM-02", "Seminar Room 2", "Seminar", 40),
    ]
    
    rooms = {}
    for code, name, rtype, capacity in rooms_data:
        room = Room.objects.create(
            code=code,
            room_type=rtype,
            capacity=capacity,
            university=uni,
            department=dept_cse if "CSE" in code else (dept_bca if "BCA" in code else None)
        )
        rooms[code] = room
        print(f"   ✅ {code} - {name} ({rtype}, {capacity} seats)")
    
    # 8. CREATE TEACHERS
    print("\n👨‍🏫 Creating Teachers...")
    faculty_list = []
    faculty_counter = 1
    
    # CSE Teachers
    for teacher_data in TEACHERS['CSE']:
        name_parts = teacher_data['name'].split(' ', 1)
        first_name = name_parts[0]
        last_name = name_parts[1] if len(name_parts) > 1 else ''
        
        teacher_user = User.objects.create(
            email=teacher_data['email'],
            username=teacher_data['email'].split('@')[0],
            first_name=first_name,
            last_name=last_name,
            role='teacher',
            university=uni
        )
        teacher_user.set_password('TeacherPassword123!')
        teacher_user.save()
        
        faculty = Faculty.objects.create(
            user=teacher_user,
            faculty_id=f"FAC{faculty_counter:03d}",
            name=teacher_data['name'],
            email=teacher_data['email'],
            department=dept_cse,
            rank=teacher_data['rank']
        )
        faculty_list.append(faculty)
        faculty_counter += 1
        print(f"   ✅ {teacher_data['name']} (CSE)")
    
    # BCA Teachers
    for teacher_data in TEACHERS['BCA']:
        name_parts = teacher_data['name'].split(' ', 1)
        first_name = name_parts[0]
        last_name = name_parts[1] if len(name_parts) > 1 else ''
        
        teacher_user = User.objects.create(
            email=teacher_data['email'],
            username=teacher_data['email'].split('@')[0],
            first_name=first_name,
            last_name=last_name,
            role='teacher',
            university=uni
        )
        teacher_user.set_password('TeacherPassword123!')
        teacher_user.save()
        
        faculty = Faculty.objects.create(
            user=teacher_user,
            faculty_id=f"FAC{faculty_counter:03d}",
            name=teacher_data['name'],
            email=teacher_data['email'],
            department=dept_bca,
            rank=teacher_data['rank']
        )
        faculty_list.append(faculty)
        faculty_counter += 1
        print(f"   ✅ {teacher_data['name']} (BCA)")
    
    # 9. ASSIGN SUBJECTS TO FACULTY (Expertise-based)
    print("\n📋 Assigning Subjects to Faculty...")
    
    # Get faculty lists
    cse_faculty = [f for f in faculty_list if f.department == dept_cse]
    bca_faculty = [f for f in faculty_list if f.department == dept_bca]
    
    # CSE Subject Assignments (Expertise-based) - ALL TEACHERS COVERED
    cse_assignments = {
        'KAS101': ['Dr. Rajesh Kumar', 'Prof. Arjun Mehta'],  # Math - Senior professor + New
        'KAS102': ['Dr. Priya Sharma', 'Dr. Neha Gupta'],  # Physics + New
        'KAS103': ['Prof. Amit Singh', 'Prof. Sanjay Verma'],  # Chemistry + New
        'KES101': ['Dr. Sneha Verma', 'Dr. Ritu Singh'],   # Electrical Engineering + New
        'KAS104': ['Dr. Priya Sharma', 'Dr. Neha Gupta'],  # Physics Lab + New
        'KAS105': ['Prof. Amit Singh', 'Prof. Sanjay Verma'],  # Chemistry Lab + New
        'KAS201': ['Dr. Rajesh Kumar', 'Dr. Pooja Saxena', 'Prof. Arjun Mehta'],  # Math-II - 3 teachers
        'KAS202': ['Prof. Rahul Gupta', 'Prof. Deepak Kumar'], # Graphics + New
        'KES201': ['Dr. Sneha Verma', 'Dr. Kavita Jain', 'Dr. Ritu Singh'],   # Basic Electronics - 3 teachers
        'KCS201': ['Dr. Anita Yadav', 'Prof. Suresh Tiwari', 'Prof. Deepak Kumar'],   # Programming - 3 teachers
        'KAS203': ['Prof. Rahul Gupta', 'Prof. Vikram Malhotra'], # Graphics Lab - 2 teachers
        'KCS202': ['Dr. Anita Yadav', 'Prof. Vikram Malhotra', 'Prof. Deepak Kumar'],  # Programming Lab - 3 teachers
    }
    
    for subject_code, teacher_names in cse_assignments.items():
        subject = subjects_map.get(subject_code)
        if not subject:
            continue
        for teacher_name in teacher_names:
            faculty = next((f for f in cse_faculty if f.name == teacher_name), None)
            if faculty:
                FacultySubject.objects.create(faculty=faculty, subject=subject)
                print(f"   ✅ {subject.code} ({subject.name}) → {faculty.name}")
    
    # BCA Subject Assignments (Expertise-based) - ALL TEACHERS COVERED
    bca_assignments = {
        'BCA101': ['Dr. Manoj Tripathi'],      # Computer Fundamentals
        'BCA102': ['Dr. Saurabh Singh'],       # Programming in C
        'BCA103': ['Prof. Sunita Patel'],      # Digital Electronics
        'BCA104': ['Dr. Vikas Sharma'],        # Mathematics
        'BCA105': ['Dr. Saurabh Singh', 'Prof. Nisha Gupta'],  # C Lab - 2 teachers
        'BCA201': ['Dr. Manoj Tripathi', 'Prof. Anjali Mishra'],      # Data Structures - 2 teachers
        'BCA202': ['Prof. Anjali Mishra'],     # Database Management
        'BCA203': ['Prof. Nisha Gupta'],       # Web Technologies
        'BCA204': ['Dr. Vikas Sharma'],        # Mathematics-II
        'BCA205': ['Prof. Anjali Mishra', 'Prof. Sunita Patel'],     # Database Lab - 2 teachers
        'BCA206': ['Prof. Nisha Gupta', 'Prof. Sunita Patel'],  # Web Tech Lab - 2 teachers
    }
    
    for subject_code, teacher_names in bca_assignments.items():
        subject = subjects_map.get(subject_code)
        if not subject:
            continue
        for teacher_name in teacher_names:
            faculty = next((f for f in bca_faculty if f.name == teacher_name), None)
            if faculty:
                FacultySubject.objects.create(faculty=faculty, subject=subject)
                print(f"   ✅ {subject.code} ({subject.name}) → {faculty.name}")
    
    # 10. CREATE CURRICULUM
    print("\n📋 Creating Curriculum...")
    
    # B.Tech CSE Curriculum
    for sem, subjects in BTECH_CSE_SUBJECTS.items():
        year = (sem + 1) // 2
        semester = 1 if sem % 2 == 1 else 2
        for s in subjects:
            Curriculum.objects.create(
                course=btech,
                subject=subjects_map[s['code']],
                year=year,
                semester=semester,
                is_core=True,
                credits=s['credits']
            )
            print(f"   ✅ {s['code']} → Year {year}, Sem {semester}")
    
    # BCA Curriculum
    for sem, subjects in BCA_SUBJECTS.items():
        year = (sem + 1) // 2
        semester = 1 if sem % 2 == 1 else 2
        for s in subjects:
            Curriculum.objects.create(
                course=bca,
                subject=subjects_map[s['code']],
                year=year,
                semester=semester,
                is_core=True,
                credits=s['credits']
            )
            print(f"   ✅ {s['code']} → Year {year}, Sem {semester}")
    
    print("\n" + "="*70)
    print("✅ ALL DATA SEEDED SUCCESSFULLY!")
    print("="*70)
    
    return {
        'university': uni,
        'courses': 2,
        'departments': 2,
        'batches': len(batches),
        'subjects': len(subjects_map),
        'teachers': len(faculty_list),
        'rooms': len(rooms),
        'curriculum': Curriculum.objects.count()
    }


def display_summary(data):
    """Display summary and credentials"""
    print("\n📋 DEMO CREDENTIALS\n")
    print("="*70)
    
    print("\n🔐 ADMIN LOGIN:")
    print(f"   Email: admin@smslucknow.ac.in")
    print(f"   Password: admin123")
    
    print("\n👨‍💼 HOD LOGINS:")
    print(f"   CSE HoD: hod.cse@smslucknow.ac.in")
    print(f"   BCA HoD: hod.bca@smslucknow.ac.in")
    print(f"   Password: HodPassword123! (same for all)")
    
    print("\n👨‍🏫 TEACHER LOGIN (sample):")
    print(f"   rajesh.kumar@smslucknow.ac.in")
    print(f"   priya.sharma@smslucknow.ac.in")
    print(f"   sunita.patel@smslucknow.ac.in")
    print(f"   Password: TeacherPassword123! (same for all)")
    
    print("\n" + "="*70)
    print("\n📊 DATA SUMMARY:")
    print(f"   University: {data['university'].name}")
    print(f"   Courses: {data['courses']} (B.Tech, BCA)")
    print(f"   Departments: {data['departments']} (CSE, BCA)")
    print(f"   Batches: {data['batches']} (CSE-A/B/C/D, BCA-A/B/C)")
    print(f"   Subjects: {data['subjects']}")
    print(f"   Teachers: {data['teachers']}")
    print(f"   Rooms: {data['rooms']}")
    print(f"   Curriculum Entries: {data['curriculum']}")
    
    print("\n🎬 READY FOR DEMO:")
    print("   1. Login as CSE HoD: hod.cse@smslucknow.ac.in")
    print("   2. Navigate to Create Timetable")
    print("   3. Select any batch (CSE-A, CSE-B, etc) and Semester 1")
    print("   4. Generate timetable using Priority Queue")
    print("   5. View and manage the generated timetable")
    print("\n")


if __name__ == '__main__':
    try:
        data = seed_all_data()
        display_summary(data)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
