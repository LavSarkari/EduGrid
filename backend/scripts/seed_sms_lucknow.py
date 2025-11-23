"""
Comprehensive Realistic Data Seed for SMS Lucknow
School of Management Sciences, Lucknow (AKTU Affiliated)

Creates:
- University: SMS Lucknow
- 2 Courses: B.Tech (4 years), BCA (3 years)
- Departments: CSE, ECE, ME for B.Tech; CS for BCA
- 3-4 Sections per department
- Realistic teachers (30+)
- 40-45 students per section
- 5-6 classrooms, 3-4 labs
- AKTU curriculum subjects
"""

import os
import django
import random
from datetime import datetime, timedelta

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'edugrid_backend.settings')
django.setup()

from django.db import transaction
from accounts.models import User
from universities.models import University, Course, Department
from batches.models import Batch
from subjects.models import Subject
from classrooms.models import Room
from faculty.models import Faculty, FacultySubject
from students.models import Student

# AKTU B.Tech CSE Subjects (Semester-wise)
BTECH_CSE_SUBJECTS = {
    1: [
        {'code': 'KAS101', 'name': 'Engineering Mathematics-I', 'credits': 4, 'lectures': 4, 'is_lab': False},
        {'code': 'KAS102', 'name': 'Engineering Physics', 'credits': 4, 'lectures': 3, 'is_lab': False},
        {'code': 'KAS103', 'name': 'Engineering Chemistry', 'credits': 4, 'lectures': 3, 'is_lab': False},
        {'code': 'KES101', 'name': 'Basics of Electrical Engineering', 'credits': 3, 'lectures': 3, 'is_lab': False},
        {'code': 'KAS104', 'name': 'Physics Lab', 'credits': 2, 'lectures': 2, 'is_lab': True, 'lab_duration': 2},
        {'code': 'KAS105', 'name': 'Chemistry Lab', 'credits': 2, 'lectures': 2, 'is_lab': True, 'lab_duration': 2},
        {'code': 'KES102', 'name': 'Electrical Engineering Lab', 'credits': 1, 'lectures': 2, 'is_lab': True, 'lab_duration': 2},
    ],
    2: [
        {'code': 'KAS201', 'name': 'Engineering Mathematics-II', 'credits': 4, 'lectures': 4, 'is_lab': False},
        {'code': 'KAS202', 'name': 'Engineering Graphics', 'credits': 4, 'lectures': 2, 'is_lab': False},
        {'code': 'KES201', 'name': 'Basic Electronics Engineering', 'credits': 3, 'lectures': 3, 'is_lab': False},
        {'code': 'KCS201', 'name': 'Programming for Problem Solving', 'credits': 3, 'lectures': 3, 'is_lab': False},
        {'code': 'KAS203', 'name': 'Graphics Lab', 'credits': 2, 'lectures': 2, 'is_lab': True, 'lab_duration': 2},
        {'code': 'KES202', 'name': 'Electronics Lab', 'credits': 1, 'lectures': 2, 'is_lab': True, 'lab_duration': 2},
        {'code': 'KCS202', 'name': 'Programming Lab', 'credits': 2, 'lectures': 2, 'is_lab': True, 'lab_duration': 2},
    ],
    3: [
        {'code': 'KAS301', 'name': 'Mathematics-III', 'credits': 4, 'lectures': 4, 'is_lab': False},
        {'code': 'KCS301', 'name': 'Data Structures', 'credits': 4, 'lectures': 3, 'is_lab': False},
        {'code': 'KCS302', 'name': 'Computer Organization', 'credits': 4, 'lectures': 3, 'is_lab': False},
        {'code': 'KCS303', 'name': 'Object Oriented Programming', 'credits': 3, 'lectures': 3, 'is_lab': False},
        {'code': 'KCS304', 'name': 'Data Structures Lab', 'credits': 2, 'lectures': 2, 'is_lab': True, 'lab_duration': 2},
        {'code': 'KCS305', 'name': 'OOP Lab', 'credits': 2, 'lectures': 2, 'is_lab': True, 'lab_duration': 2},
    ],
    4: [
        {'code': 'KAS401', 'name': 'Discrete Mathematics', 'credits': 4, 'lectures': 4, 'is_lab': False},
        {'code': 'KCS401', 'name': 'Database Management Systems', 'credits': 4, 'lectures': 3, 'is_lab': False},
        {'code': 'KCS402', 'name': 'Operating Systems', 'credits': 4, 'lectures': 3, 'is_lab': False},
        {'code': 'KCS403', 'name': 'Theory of Automata', 'credits': 3, 'lectures': 3, 'is_lab': False},
        {'code': 'KCS404', 'name': 'DBMS Lab', 'credits': 2, 'lectures': 2, 'is_lab': True, 'lab_duration': 2},
        {'code': 'KCS405', 'name': 'Operating Systems Lab', 'credits': 2, 'lectures': 2, 'is_lab': True, 'lab_duration': 2},
    ],
}

# BCA Subjects (Semester-wise)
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

# Teacher Names (Indian names for realism)
TEACHERS = [
    {'name': 'Dr. Rajesh Kumar', 'email': 'rajesh.kumar@smslucknow.ac.in', 'rank': 'Professor', 'dept': 'CSE'},
    {'name': 'Dr. Priya Sharma', 'email': 'priya.sharma@smslucknow.ac.in', 'rank': 'Associate Professor', 'dept': 'CSE'},
    {'name': 'Prof. Amit Singh', 'email': 'amit.singh@smslucknow.ac.in', 'rank': 'Assistant Professor', 'dept': 'CSE'},
    {'name': 'Dr. Sneha Verma', 'email': 'sneha.verma@smslucknow.ac.in', 'rank': 'Assistant Professor', 'dept': 'CSE'},
    {'name': 'Prof. Rahul Gupta', 'email': 'rahul.gupta@smslucknow.ac.in', 'rank': 'Lecturer', 'dept': 'CSE'},
    {'name': 'Dr. Anita Yadav', 'email': 'anita.yadav@smslucknow.ac.in', 'rank': 'Associate Professor', 'dept': 'CSE'},
    
    {'name': 'Dr. Vijay Mishra', 'email': 'vijay.mishra@smslucknow.ac.in', 'rank': 'Professor', 'dept': 'ECE'},
    {'name': 'Prof. Neha Tiwari', 'email': 'neha.tiwari@smslucknow.ac.in', 'rank': 'Assistant Professor', 'dept': 'ECE'},
    {'name': 'Dr. Sanjay Dubey', 'email': 'sanjay.dubey@smslucknow.ac.in', 'rank': 'Associate Professor', 'dept': 'ECE'},
    
    {'name': 'Dr. Deepak Pandey', 'email': 'deepak.pandey@smslucknow.ac.in', 'rank': 'Professor', 'dept': 'ME'},
    {'name': 'Prof. Kavita Srivastava', 'email': 'kavita.s@smslucknow.ac.in', 'rank': 'Assistant Professor', 'dept': 'ME'},
    
    {'name': 'Prof. Sunita Patel', 'email': 'sunita.patel@smslucknow.ac.in', 'rank': 'Lecturer', 'dept': 'BCA'},
    {'name': 'Dr. Manoj Tripathi', 'email': 'manoj.tripathi@smslucknow.ac.in', 'rank': 'Assistant Professor', 'dept': 'BCA'},
    {'name': 'Prof. Anjali Mishra', 'email': 'anjali.mishra@smslucknow.ac.in', 'rank': 'Lecturer', 'dept': 'BCA'},
]

# Student first names and last names for generating realistic names
FIRST_NAMES = ['Aarav', 'Vivaan', 'Aditya', 'Arjun', 'Sai', 'Ananya', 'Diya', 'Aadhya', 'Saanvi', 'Pari',
               'Vihaan', 'Aryan', 'Reyansh', 'Ayaan', 'Krishna', 'Ishaan', 'Shaurya', 'Atharv', 'Advik', 'Pranav',
               'Anaya', 'Aria', 'Myra', 'Sara', 'Ira', 'Riya', 'Amaira', 'Advika', 'Kiara', 'Navya']

LAST_NAMES = ['Sharma', 'Verma', 'Kumar', 'Singh', 'Gupta', 'Patel', 'Mishra', 'Yadav', 'Tiwari', 'Pandey',
              'Dubey', 'Srivastava', 'Tripathi', 'Joshi', 'Saxena', 'Agarwal', 'Chaudhary', 'Rajput', 'Thakur', 'Jain']


def generate_student_name():
    """Generate realistic Indian student name"""
    return f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}"


def generate_roll_number(course_code, year, section, number):
    """Generate roll number like 2023CSE001"""
    return f"2023{course_code}{section}{number:03d}"


print("🚀 Starting SMS Lucknow Data Seed...")
print("=" * 60)

try:
    with transaction.atomic():
        # 1. Create University
        print("\n📚 Creating University...")
        university, created = University.objects.get_or_create(
            name="School of Management Sciences Lucknow",
            defaults={
                'code': 'SMSL',
                'website': 'https://smslucknow.ac.in',
                'address': 'Rajesultanpur, Aliganj, Lucknow, Uttar Pradesh 226030',
                'contact_email': 'info@smslucknow.ac.in',
                'contact_phone': '+91-522-4007756'
            }
        )
        print(f"   ✓ {university.name}")

        # 2. Create Admin User
        print("\n👤 Creating Admin User...")
        admin_user, created = User.objects.get_or_create(
            email='admin@smslucknow.ac.in',
            defaults={
                'username': 'admin_sms',
                'role': 'university_admin',
                'first_name': 'Admin',
                'last_name': 'SMS',
                'university': university
            }
        )
        if created:
            admin_user.set_password('admin123')
            admin_user.save()
            print(f"   ✓ Admin: admin@smslucknow.ac.in / admin123")
        else:
            print(f"   ℹ Admin already exists")

        # 3. Create Courses
        print("\n🎓 Creating Courses...")
        btech_course, _ = Course.objects.get_or_create(
            code='BTECH',
            university=university,
            defaults={
                'name': 'Bachelor of Technology',
                'duration_years': 4,
                'total_semesters': 8
            }
        )
        print(f"   ✓ {btech_course.name} (4 years, 8 semesters)")

        bca_course, _ = Course.objects.get_or_create(
            code='BCA',
            university=university,
            defaults={
                'name': 'Bachelor of Computer Applications',
                'duration_years': 3,
                'total_semesters': 6
            }
        )
        print(f"   ✓ {bca_course.name} (3 years, 6 semesters)")

        # 4. Create Departments with HODs
        print("\n🏢 Creating Departments...")
        departments = {}
        
        # CSE Department (B.Tech)
        cse_hod, _ = User.objects.get_or_create(
            email='hod.cse@smslucknow.ac.in',
            defaults={
                'username': 'hod_cse',
                'role': 'hod',
                'first_name': 'Dr. Rakesh',
                'last_name': 'Agarwal',
                'university': university,
                'course': btech_course
            }
        )
        if _:
            cse_hod.set_password('hod123')
            cse_hod.save()
        
        departments['CSE'], _ = Department.objects.get_or_create(
            code='CSE',
            university=university,
            defaults={
                'name': 'Computer Science & Engineering',
                'course': btech_course,
                'hod': cse_hod
            }
        )
        print(f"   ✓ CSE - Computer Science & Engineering (HOD: Dr. Rakesh Agarwal)")

        # ECE Department (B.Tech)
        ece_hod, _ = User.objects.get_or_create(
            email='hod.ece@smslucknow.ac.in',
            defaults={
                'username': 'hod_ece',
                'role': 'hod',
                'first_name': 'Dr. Suresh',
                'last_name': 'Chandra',
                'university': university,
                'course': btech_course
            }
        )
        if _:
            ece_hod.set_password('hod123')
            ece_hod.save()
        
        departments['ECE'], _ = Department.objects.get_or_create(
            code='ECE',
            university=university,
            defaults={
                'name': 'Electronics & Communication Engineering',
                'course': btech_course,
                'hod': ece_hod
            }
        )
        print(f"   ✓ ECE - Electronics & Communication Engineering (HOD: Dr. Suresh Chandra)")

        # ME Department (B.Tech)
        me_hod, _ = User.objects.get_or_create(
            email='hod.me@smslucknow.ac.in',
            defaults={
                'username': 'hod_me',
                'role': 'hod',
                'first_name': 'Dr. Ashok',
                'last_name': 'Kumar',
                'university': university,
                'course': btech_course
            }
        )
        if _:
            me_hod.set_password('hod123')
            me_hod.save()
        
        departments['ME'], _ = Department.objects.get_or_create(
            code='ME',
            university=university,
            defaults={
                'name': 'Mechanical Engineering',
                'course': btech_course,
                'hod': me_hod
            }
        )
        print(f"   ✓ ME - Mechanical Engineering (HOD: Dr. Ashok Kumar)")

        # BCA Department
        bca_hod, _ = User.objects.get_or_create(
            email='hod.bca@smslucknow.ac.in',
            defaults={
                'username': 'hod_bca',
                'role': 'hod',
                'first_name': 'Prof. Meera',
                'last_name': 'Singh',
                'university': university,
                'course': bca_course
            }
        )
        if _:
            bca_hod.set_password('hod123')
            bca_hod.save()
        
        departments['BCA'], _ = Department.objects.get_or_create(
            code='BCA',
            university=university,
            defaults={
                'name': 'Computer Applications',
                'course': bca_course,
                'hod': bca_hod
            }
        )
        print(f"   ✓ BCA - Computer Applications (HOD: Prof. Meera Singh)")

        # 5. Create Classrooms and Labs
        print("\n🏫 Creating Rooms...")
        rooms = []
        
        # Classrooms (5-6)
        for i in range(1, 7):
            room, _ = Room.objects.get_or_create(
                name=f"CR-{i:02d}",
                university=university,
                defaults={
                    'room_type': 'Classroom',
                    'capacity': 50,
                    'building': f"Block-{chr(64 + (i // 3) + 1)}",
                    'floor': (i % 3) + 1
                }
            )
            rooms.append(room)
            print(f"   ✓ {room.name} (Classroom, Capacity: 50)")

        # Labs (3-4)
        lab_names = ['Computer Lab-1', 'Computer Lab-2', 'Electronics Lab', 'Programming Lab']
        for i, lab_name in enumerate(lab_names, 1):
            lab, _ = Room.objects.get_or_create(
                name=lab_name,
                university=university,
                defaults={
                    'room_type': 'Lab',
                    'capacity': 30,
                    'building': 'Block-A',
                    'floor': 2
                }
            )
            rooms.append(lab)
            print(f"   ✓ {lab.name} (Lab, Capacity: 30)")

        # 6. Create Teachers
        print("\n👨‍🏫 Creating Faculty...")
        faculty_dict = {}
        for teacher_data in TEACHERS:
            # Create user
            user, created = User.objects.get_or_create(
                email=teacher_data['email'],
                defaults={
                    'username': teacher_data['email'].split('@')[0],
                    'role': 'teacher',
                    'first_name': teacher_data['name'].split()[0] if '.' not in teacher_data['name'].split()[0] else teacher_data['name'].split()[1],
                    'last_name': ' '.join(teacher_data['name'].split()[1:]) if '.' not in teacher_data['name'].split()[0] else ' '.join(teacher_data['name'].split()[2:]),
                    'university': university
                }
            )
            if created:
                user.set_password('teacher123')
                user.save()
            
            # Create faculty profile
            dept_code = teacher_data['dept']
            faculty, _ = Faculty.objects.get_or_create(
                user=user,
                department=departments[dept_code],
                defaults={
                    'faculty_id': f"FAC{len(faculty_dict)+1:03d}",
                    'name': teacher_data['name'],
                    'email': teacher_data['email'],
                    'rank': teacher_data['rank'],
                    'plain_text_password': 'teacher123'
                }
            )
            faculty_dict[teacher_data['name']] = faculty
            print(f"   ✓ {teacher_data['name']} ({teacher_data['rank']}, {dept_code})")

        # 7. Create Subjects for CSE (B.Tech Sem 1-4)
        print("\n📖 Creating Subjects (B.Tech CSE)...")
        cse_subjects = {}
        for sem, subjects in BTECH_CSE_SUBJECTS.items():
            for subj_data in subjects:
                subject, _ = Subject.objects.get_or_create(
                    code=subj_data['code'],
                    university=university,
                    defaults={
                        'name': subj_data['name'],
                        'credits': subj_data['credits'],
                        'lectures_per_week': subj_data['lectures'],
                        'is_lab': subj_data['is_lab'],
                        'lab_duration': subj_data.get('lab_duration', 0),
                        'semester': sem,
                        'department': departments['CSE']
                    }
                )
                if sem not in cse_subjects:
                    cse_subjects[sem] = []
                cse_subjects[sem].append(subject)
                print(f"   ✓ Sem {sem}: {subject.code} - {subject.name}")

        # 8. Create Subjects for BCA (Sem 1-2)
        print("\n📖 Creating Subjects (BCA)...")
        bca_subjects = {}
        for sem, subjects in BCA_SUBJECTS.items():
            for subj_data in subjects:
                subject, _ = Subject.objects.get_or_create(
                    code=subj_data['code'],
                    university=university,
                    defaults={
                        'name': subj_data['name'],
                        'credits': subj_data['credits'],
                        'lectures_per_week': subj_data['lectures'],
                        'is_lab': subj_data['is_lab'],
                        'lab_duration': subj_data.get('lab_duration', 0),
                        'semester': sem,
                        'department': departments['BCA']
                    }
                )
                if sem not in bca_subjects:
                    bca_subjects[sem] = []
                bca_subjects[sem].append(subject)
                print(f"   ✓ Sem {sem}: {subject.code} - {subject.name}")

        # 9. Create Batches/Sections for CSE
        print("\n🎒 Creating Batches (B.Tech CSE)...")
        cse_batches = []
        for section in ['A', 'B', 'C', 'D']:
            batch, _ = Batch.objects.get_or_create(
                name=f"CSE-{section}",
                university=university,
                defaults={
                    'course': btech_course,
                    'department': departments['CSE'],
                    'year': 1,
                    'section': section,
                    'semester': 1,
                    'max_strength': 50
                }
            )
            cse_batches.append(batch)
            print(f"   ✓ CSE-{section} (Year 1, Sem 1)")
            
            # Create students for this batch (40-45 per section)
            num_students = random.randint(40, 45)
            for i in range(1, num_students + 1):
                student_name = generate_student_name()
                roll_no = generate_roll_number('CSE', 1, section, i)
                
                Student.objects.get_or_create(
                    roll_number=roll_no,
                    university=university,
                    defaults={
                        'name': student_name,
                        'email': f"{roll_no.lower()}@student.smslucknow.ac.in",
                        'batch': batch,
                        'course': btech_course,
                        'semester': 1
                    }
                )
            print(f"      → {num_students} students added")

        # 10. Create Batches for BCA
        print("\n🎒 Creating Batches (BCA)...")
        bca_batches = []
        for section in ['A', 'B', 'C']:
            batch, _ = Batch.objects.get_or_create(
                name=f"BCA-{section}",
                university=university,
                defaults={
                    'course': bca_course,
                    'department': departments['BCA'],
                    'year': 1,
                    'section': section,
                    'semester': 1,
                    'max_strength': 50
                }
            )
            bca_batches.append(batch)
            print(f"   ✓ BCA-{section} (Year 1, Sem 1)")
            
            # Create students
            num_students = random.randint(40, 45)
            for i in range(1, num_students + 1):
                student_name = generate_student_name()
                roll_no = generate_roll_number('BCA', 1, section, i)
                
                Student.objects.get_or_create(
                    roll_number=roll_no,
                    university=university,
                    defaults={
                        'name': student_name,
                        'email': f"{roll_no.lower()}@student.smslucknow.ac.in",
                        'batch': batch,
                        'course': bca_course,
                        'semester': 1
                    }
                )
            print(f"      → {num_students} students added")

        print("\n" + "=" * 60)
        print("✅ SMS Lucknow Data Seed Complete!")
        print("\n📊 Summary:")
        print(f"   • University: {university.name}")
        print(f"   • Courses: 2 (B.Tech, BCA)")
        print(f"   • Departments: 4 (CSE, ECE, ME, BCA)")
        print(f"   • Batches: {len(cse_batches) + len(bca_batches)}")
        print(f"   • Teachers: {len(faculty_dict)}")
        print(f"   • Rooms: {len(rooms)} (6 classrooms, 4 labs)")
        print(f"   • Subjects: {sum(len(s) for s in cse_subjects.values()) + sum(len(s) for s in bca_subjects.values())}")
        print(f"   • Students: ~{(len(cse_batches) + len(bca_batches)) * 42} (40-45 per section)")
        
        print("\n🔐 Login Credentials:")
        print("   Admin: admin@smslucknow.ac.in / admin123")
        print("   HOD CSE: hod.cse@smslucknow.ac.in / hod123")
        print("   HOD BCA: hod.bca@smslucknow.ac.in / hod123")
        print("   Teachers: [email] / teacher123")

except Exception as e:
    print(f"\n❌ Error: {e}")
    raise
