"""
Comprehensive Seed Data Script - Realistic University Setup
Creates data as if a real HOD completed the onboarding process
Supports SEMESTER-WISE timetable generation
"""
import os
import django
import sys

sys.path.append(r'c:\Users\LavSarkari\Desktop\edugrid\backend')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'edugrid_backend.settings')
django.setup()

from django.contrib.auth import get_user_model
from django.db import transaction
from batches.models import Batch
from subjects.models import Subject
from faculty.models import Faculty, FacultySubject, FacultyWorkloadConstraints
from rooms.models import Room
from universities.models import University, Department, Course
from curriculum.models import Curriculum, ElectiveGroup, ElectiveOption

User = get_user_model()

@transaction.atomic
def seed_realistic_data():
    """Seed complete realistic data"""
    
    print("\n" + "="*70)
    print("🌱 SEEDING REALISTIC UNIVERSITY DATA")
    print("="*70 + "\n")
    
    # ============== STEP 1: University & Admin ==============
    print("📌 Step 1: Creating University & Admin User...")
    
    university, _ = University.objects.get_or_create(
        code='TECHUNI',
        defaults={
            'name': 'Tech University of Excellence',
            'address': 'Knowledge Park, Tech City, India - 201301',
            'contact_email': 'admin@techuni.edu.in',
            'contact_phone': '+91-120-1234567',
            'is_active': True
        }
    )
    
    # Admin user
    admin_user, created = User.objects.get_or_create(
        username='admin_tech',
        defaults={
            'email': 'admin@techuni.edu.in',
            'role': 'university_admin',
            'onboarding_completed': True,
            'university': university
        }
    )
    if created:
        admin_user.set_password('admin123')
        admin_user.save()
    
    university.admin = admin_user
    university.save()
    
    print(f"   ✅ University: {university.name}")
    print(f"   ✅ Admin: {admin_user.username}")
    
    # ============== STEP 2: Courses ==============
    print("\n📌 Step 2: Creating Courses...")
    
    cs_course, _ = Course.objects.get_or_create(
        code='BTECH-CS',
        university=university,
        defaults={
            'name': 'B.Tech Computer Science & Engineering',
            'duration_years': 4
        }
    )
    
    ece_course, _ = Course.objects.get_or_create(
        code='BTECH-ECE',
        university=university,
        defaults={
            'name': 'B.Tech Electronics & Communication',
            'duration_years': 4
        }
    )
    
    print(f"   ✅ {cs_course.name}")
    print(f"   ✅ {ece_course.name}")
    
    # ============== STEP 3: Departments & HODs ==============
    print("\n📌 Step 3: Creating Departments & HOD Users...")
    
    # CS Department
    hod_cs, created = User.objects.get_or_create(
        username='hod_cs',
        defaults={
            'email': 'hod.cs@techuni.edu.in',
            'role': 'hod',
            'onboarding_completed': True,
            'university': university
        }
    )
    if created:
        hod_cs.set_password('hod123')
        hod_cs.save()
    
    cs_dept, _ = Department.objects.get_or_create(
        code='CSE',
        university=university,
        defaults={
            'name': 'Computer Science & Engineering',
            'course': cs_course,
            'hod': hod_cs
        }
    )
    
    # ECE Department
    hod_ece, created = User.objects.get_or_create(
        username='hod_ece',
        defaults={
            'email': 'hod.ece@techuni.edu.in',
            'role': 'hod',
            'onboarding_completed': True,
            'university': university
        }
    )
    if created:
        hod_ece.set_password('hod123')
        hod_ece.save()
    
    ece_dept, _ = Department.objects.get_or_create(
        code='ECE',
        university=university,
        defaults={
            'name': 'Electronics & Communication',
            'course': ece_course,
            'hod': hod_ece
        }
    )
    
    print(f"   ✅ {cs_dept.name} - HOD: {hod_cs.username}")
    print(f"   ✅ {ece_dept.name} - HOD: {hod_ece.username}")
    
    # ============== STEP 4: Subjects (Semester-wise for CS) ==============
    print("\n📌 Step 4: Creating Subjects (Semester-wise)...")
    
    # Year 2, Semester 1 - 8 subjects
    y2s1_subjects = [
        {'code': 'CS201', 'name': 'Data Structures', 'credits': 4, 'type': 'Theory'},
        {'code': 'CS202', 'name': 'Database Management Systems', 'credits': 4, 'type': 'Theory'},
        {'code': 'CS203', 'name': 'Operating Systems', 'credits': 3, 'type': 'Theory'},
        {'code': 'CS204', 'name': 'Computer Networks', 'credits': 3, 'type': 'Theory'},
        {'code': 'CS205', 'name': 'Software Engineering', 'credits': 3, 'type': 'Theory'},
        {'code': 'CS206', 'name': 'Data Structures Lab', 'credits': 2, 'type': 'Lab'},
        {'code': 'CS207', 'name': 'DBMS Lab', 'credits': 2, 'type': 'Lab'},
        {'code': 'MA201', 'name': 'Discrete Mathematics', 'credits': 3, 'type': 'Theory'},
    ]
    
    # Year 2, Semester 2 - 8 subjects
    y2s2_subjects = [
        {'code': 'CS211', 'name': 'Design & Analysis of Algorithms', 'credits': 4, 'type': 'Theory'},
        {'code': 'CS212', 'name': 'Computer Architecture', 'credits': 3, 'type': 'Theory'},
        {'code': 'CS213', 'name': 'Theory of Computation', 'credits': 3, 'type': 'Theory'},
        {'code': 'CS214', 'name': 'Web Technologies', 'credits': 3, 'type': 'Theory'},
        {'code': 'CS215', 'name': 'Object Oriented Programming', 'credits': 3, 'type': 'Theory'},
        {'code': 'CS216', 'name': 'Algorithms Lab', 'credits': 2, 'type': 'Lab'},
        {'code': 'CS217', 'name': 'Web Dev Lab', 'credits': 2, 'type': 'Lab'},
        {'code': 'MA202', 'name': 'Probability & Statistics', 'credits': 3, 'type': 'Theory'},
    ]
    
    all_subjects_data = y2s1_subjects + y2s2_subjects
    created_subjects = {}
    
    for subj_data in all_subjects_data:
        subject, _ = Subject.objects.get_or_create(
            code=subj_data['code'],
            university=university,
            defaults={'name': subj_data['name']}
        )
        created_subjects[subj_data['code']] = subject
    
    print(f"   ✅ Created {len(created_subjects)} subjects (8 for Sem 1, 8 for Sem 2)")
    
    # ============== STEP 5: Curriculum Mapping (SEMESTER-WISE) ==============
    print("\n📌 Step 5: Mapping Curriculum (Semester-wise)...")
    
    # Year 2, Semester 1
    for subj_data in y2s1_subjects:
        Curriculum.objects.get_or_create(
            course=cs_course,
            year=2,
            semester=1,
            subject=created_subjects[subj_data['code']],
            defaults={
                'is_core': True,
                'credits': subj_data['credits']
            }
        )
    
    # Year 2, Semester 2
    for subj_data in y2s2_subjects:
        Curriculum.objects.get_or_create(
            course=cs_course,
            year=2,
            semester=2,
            subject=created_subjects[subj_data['code']],
            defaults={
                'is_core': True,
                'credits': subj_data['credits']
            }
        )
    
    print(f"   ✅ Mapped Year 2, Semester 1: {len(y2s1_subjects)} subjects")
    print(f"   ✅ Mapped Year 2, Semester 2: {len(y2s2_subjects)} subjects")
    
    # ============== STEP 6: Batches (2 Sections) ==============
    print("\n📌 Step 6: Creating Batches (2 Sections)...")
    
    # Section A
    batch_2a, _ = Batch.objects.get_or_create(
        code='Y2-CS-A',
        department=cs_dept,
        defaults={
            'program': 'B.Tech',
            'year': 2,
            'section': 'A',
            'student_count': 60,
            'course': cs_course
        }
    )
    
    # Section B
    batch_2b, _ = Batch.objects.get_or_create(
        code='Y2-CS-B',
        department=cs_dept,
        defaults={
            'program': 'B.Tech',
            'year': 2,
            'section': 'B',
            'student_count': 58,
            'course': cs_course
        }
    )
    
    print(f"   ✅ {batch_2a.code} - {batch_2a.student_count} students")
    print(f"   ✅ {batch_2b.code} - {batch_2b.student_count} students")
    
    # ============== STEP 7: Faculty Members (Realistic) ==============
    print("\n📌 Step 7: Creating Faculty Members...")
    
    faculty_data = [
        # Senior Faculty
        {'id': 'FAC001', 'name': 'Dr. Rajesh Kumar', 'rank': 'Professor', 'email': 'rajesh.kumar@techuni.edu.in'},
        {'id': 'FAC002', 'name': 'Dr. Priya Sharma', 'rank': 'Professor', 'email': 'priya.sharma@techuni.edu.in'},
        {'id': 'FAC003', 'name': 'Dr. Amit Verma', 'rank': 'Associate Professor', 'email': 'amit.verma@techuni.edu.in'},
        {'id': 'FAC004', 'name': 'Dr. Sneha Gupta', 'rank': 'Associate Professor', 'email': 'sneha.gupta@techuni.edu.in'},
        
        # Assistant Professors
        {'id': 'FAC005', 'name': 'Dr. Vikram Singh', 'rank': 'Assistant Professor', 'email': 'vikram.singh@techuni.edu.in'},
        {'id': 'FAC006', 'name': 'Dr. Anjali Patel', 'rank': 'Assistant Professor', 'email': 'anjali.patel@techuni.edu.in'},
        {'id': 'FAC007', 'name': 'Dr. Rahul Mehta', 'rank': 'Assistant Professor', 'email': 'rahul.mehta@techuni.edu.in'},
        {'id': 'FAC008', 'name': 'Dr. Neha Agarwal', 'rank': 'Assistant Professor', 'email': 'neha.agarwal@techuni.edu.in'},
        
        # Lecturers
        {'id': 'FAC009', 'name': 'Mr. Karan Joshi', 'rank': 'Lecturer', 'email': 'karan.joshi@techuni.edu.in'},
        {'id': 'FAC010', 'name': 'Ms. Pooja Reddy', 'rank': 'Lecturer', 'email': 'pooja.reddy@techuni.edu.in'},
    ]
    
    created_faculty = {}
    for fac_data in faculty_data:
        faculty, _ = Faculty.objects.get_or_create(
            faculty_id=fac_data['id'],
            department=cs_dept,
            defaults={
                'name': fac_data['name'],
                'email': fac_data['email'],
                'rank': fac_data['rank']
            }
        )
        created_faculty[fac_data['id']] = faculty
        
        # Create workload constraints
        FacultyWorkloadConstraints.objects.get_or_create(
            faculty=faculty,
            defaults={
                'min_hours_per_week': 12,
                'max_hours_per_week': 18,
                'preferred_hours_per_week': 15,
                'max_hours_per_day': 6,
                'max_consecutive_periods': 3
            }
        )
    
    print(f"   ✅ Created {len(created_faculty)} faculty members")
    
    # ============== STEP 8: Faculty-Subject Mapping ==============
    print("\n📌 Step 8: Mapping Faculty to Subjects...")
    
    # Realistic faculty-subject mapping
    faculty_subject_mapping = {
        'FAC001': ['CS201', 'CS206'],  # Data Structures + Lab
        'FAC002': ['CS202', 'CS207'],  # DBMS + Lab
        'FAC003': ['CS203'],           # Operating Systems
        'FAC004': ['CS204'],           # Computer Networks
        'FAC005': ['CS205'],           # Software Engineering
        'FAC006': ['MA201'],           # Discrete Math
        'FAC007': ['CS211', 'CS216'],  # Algorithms + Lab
        'FAC008': ['CS212'],           # Computer Architecture
        'FAC009': ['CS213'],           # Theory of Computation
        'FAC010': ['CS214', 'CS217'],  # Web Tech + Lab
        # Some can teach multiple subjects
        'FAC001': ['CS201', 'CS206', 'CS211'],  # Senior prof can teach multiple
        'FAC003': ['CS203', 'CS215'],  # OS + OOP
    }
    
    mapping_count = 0
    for fac_id, subject_codes in faculty_subject_mapping.items():
        faculty = created_faculty[fac_id]
        for subj_code in subject_codes:
            if subj_code in created_subjects:
                FacultySubject.objects.get_or_create(
                    faculty=faculty,
                    subject=created_subjects[subj_code],
                    defaults={'is_primary': True}
                )
                mapping_count += 1
    
    print(f"   ✅ Created {mapping_count} faculty-subject mappings")
    
    # ============== STEP 9: Rooms/Classrooms ==============
    print("\n📌 Step 9: Creating Rooms & Labs...")
    
    rooms_data = [
        # Lecture Halls
        {'code': 'LH-301', 'capacity': 70, 'type': 'Lecture'},
        {'code': 'LH-302', 'capacity': 70, 'type': 'Lecture'},
        {'code': 'LH-303', 'capacity': 70, 'type': 'Lecture'},
        {'code': 'LH-304', 'capacity': 65, 'type': 'Lecture'},
        {'code': 'LH-305', 'capacity': 65, 'type': 'Lecture'},
        
        # Classrooms
        {'code': 'CR-201', 'capacity': 60, 'type': 'Lecture'},
        {'code': 'CR-202', 'capacity': 60, 'type': 'Lecture'},
        {'code': 'CR-203', 'capacity': 60, 'type': 'Lecture'},
        
        # Labs
        {'code': 'LAB-CS1', 'capacity': 40, 'type': 'Lab'},
        {'code': 'LAB-CS2', 'capacity': 40, 'type': 'Lab'},
        {'code': 'LAB-CS3', 'capacity': 35, 'type': 'Lab'},
        {'code': 'LAB-CS4', 'capacity': 35, 'type': 'Lab'},
        
        # Shared (university-wide)
        {'code': 'AUDITORIUM', 'capacity': 200, 'type': 'Seminar', 'shared': True},
        {'code': 'SEMINAR-1', 'capacity': 50, 'type': 'Seminar', 'shared': True},
    ]
    
    for room_data in rooms_data:
        Room.objects.get_or_create(
            code=room_data['code'],
            university=university,
            defaults={
                'capacity': room_data['capacity'],
                'room_type': room_data['type'],
                'department': None if room_data.get('shared') else cs_dept
            }
        )
    
    print(f"   ✅ Created {len(rooms_data)} rooms (8 classrooms, 4 labs, 2 shared)")
    
    # ============== SUMMARY ==============
    print("\n" + "="*70)
    print("✅ SEED DATA CREATION COMPLETE!")
    print("="*70)
    print(f"\n📊 Summary:")
    print(f"   🏛️  University: {university.name}")
    print(f"   🎓 Courses: 2 (B.Tech CS, B.Tech ECE)")
    print(f"   🏢 Departments: 2 (CSE, ECE)")
    print(f"   👥 HOD Users: 2 (hod_cs, hod_ece)")
    print(f"   📚 Subjects: {len(created_subjects)} (16 total - 8 per semester)")
    print(f"   👨‍🏫 Faculty: {len(created_faculty)} members")
    print(f"   🏫 Rooms: {len(rooms_data)} (includes labs and lecture halls)")
    print(f"   📖 Batches: 2 sections (Y2-CS-A: 60 students, Y2-CS-B: 58 students)")
    print(f"   🗺️  Curriculum: Mapped for Year 2, Semesters 1 & 2")
    
    print(f"\n🔑 Login Credentials:")
    print(f"   Admin: username='admin_tech', password='admin123'")
    print(f"   HOD CS: username='hod_cs', password='hod123'")
    print(f"   HOD ECE: username='hod_ece', password='hod123'")
    
    print(f"\n🧪 Ready to Test:")
    print(f"   - Batch: Y2-CS-A (Year 2, Section A)")
    print(f"   - Semester: 1 or 2")
    print(f"   - Subjects: 8 per semester")
    print(f"   - Faculty: {len(created_faculty)} available")
    print(f"   - Rooms: {len(rooms_data)} available")
    
    print("\n" + "="*70)
    
    return {
        'university': university,
        'departments': [cs_dept, ece_dept],
        'batches': [batch_2a, batch_2b],
        'faculty': created_faculty,
        'subjects': created_subjects,
        'hod_cs': hod_cs,
        'hod_ece': hod_ece
    }


if __name__ == '__main__':
    try:
        print("\n🌱 Starting comprehensive data seeding...")
        data = seed_realistic_data()
        print("\n🎉 SUCCESS! Database seeded with realistic data!")
        print("\n💡 You can now:")
        print("   1. Login as HOD (hod_cs / hod123)")
        print("   2. Generate timetable for Y2-CS-A or Y2-CS-B")
        print("   3. Choose Semester 1 or Semester 2")
        print("   4. Get 4 alternative timetables with analytics!")
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
