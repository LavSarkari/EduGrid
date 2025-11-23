"""
Comprehensive AKTU B.Tech Seed Data
Creates realistic data for all 4 years (even semesters: 2, 4, 6, 8)
2 sections each (A & B)
Based on AKTU Computer Science & Engineering curriculum
"""
import os
import sys
import django

sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'edugrid_backend.settings')
django.setup()

from django.contrib.auth import get_user_model
from universities.models import University, Department, Course
from batches.models import Batch
from subjects.models import Subject
from faculty.models import Faculty, FacultySubject, FacultyWorkloadConstraints
from rooms.models import Room
from curriculum.models import Curriculum

User = get_user_model()

# AKTU CSE Curriculum (Even Semesters)
AKTU_CSE_SUBJECTS = {
    2: [  # Semester 2
        {'name': 'Physics', 'code': 'KAS203T', 'credits': 3, 'lectures_per_week': 3, 'is_lab': False},
        {'name': 'Physics Lab', 'code': 'KAS253P', 'credits': 1, 'lectures_per_week': 2, 'is_lab': True, 'lab_duration': 2},
        {'name': 'Mathematics-II', 'code': 'KAS204T', 'credits': 4, 'lectures_per_week': 4, 'is_lab': False},
        {'name': 'Basic Electrical Engineering', 'code': 'KEC207T', 'credits': 3, 'lectures_per_week': 3, 'is_lab': False},
        {'name': 'Basic Electrical Lab', 'code': 'KEC257P', 'credits': 1, 'lectures_per_week': 2, 'is_lab': True, 'lab_duration': 2},
        {'name': 'Engineering Graphics', 'code': 'KME208T', 'credits': 3, 'lectures_per_week': 3, 'is_lab': False},
        {'name': 'Programming for Problem Solving', 'code': 'KCS201T', 'credits': 3, 'lectures_per_week': 3, 'is_lab': False},
        {'name': 'Programming Lab', 'code': 'KCS251P', 'credits': 2, 'lectures_per_week': 2, 'is_lab': True, 'lab_duration': 2},
    ],
    4: [  # Semester 4
        {'name': 'Data Structures', 'code': 'KCS401', 'credits': 3, 'lectures_per_week': 3, 'is_lab': False},
        {'name': 'Data Structures Lab', 'code': 'KCS451', 'credits': 1, 'lectures_per_week': 2, 'is_lab': True, 'lab_duration': 2},
        {'name': 'Computer Organization', 'code': 'KCS402', 'credits': 3, 'lectures_per_week': 3, 'is_lab': False},
        {'name': 'Operating Systems', 'code': 'KCS403', 'credits': 3, 'lectures_per_week': 3, 'is_lab': False},
        {'name': 'OS Lab', 'code': 'KCS453', 'credits': 1, 'lectures_per_week': 2, 'is_lab': True, 'lab_duration': 2},
        {'name': 'Mathematics-IV', 'code': 'KAS404', 'credits': 4, 'lectures_per_week': 4, 'is_lab': False},
        {'name': 'Digital Logic Design', 'code': 'KEC405', 'credits': 3, 'lectures_per_week': 3, 'is_lab': False},
        {'name': 'Digital Lab', 'code': 'KEC455', 'credits': 1, 'lectures_per_week': 2, 'is_lab': True, 'lab_duration': 2},
        {'name': 'Technical Communication', 'code': 'KAS406', 'credits': 2, 'lectures_per_week': 2, 'is_lab': False},
    ],
    6: [  # Semester 6
        {'name': 'Database Management Systems', 'code': 'KCS601', 'credits': 3, 'lectures_per_week': 3, 'is_lab': False},
        {'name': 'DBMS Lab', 'code': 'KCS651', 'credits': 1, 'lectures_per_week': 2, 'is_lab': True, 'lab_duration': 2},
        {'name': 'Computer Networks', 'code': 'KCS602', 'credits': 3, 'lectures_per_week': 3, 'is_lab': False},
        {'name': 'Networks Lab', 'code': 'KCS652', 'credits': 1, 'lectures_per_week': 2, 'is_lab': True, 'lab_duration': 2},
        {'name': 'Theory of Computation', 'code': 'KCS603', 'credits': 3, 'lectures_per_week': 3, 'is_lab': False},
        {'name': 'Software Engineering', 'code': 'KCS604', 'credits': 3, 'lectures_per_week': 3, 'is_lab': False},
        {'name': 'Web Technologies', 'code': 'KCS605', 'credits': 3, 'lectures_per_week': 3, 'is_lab': False},
        {'name': 'Web Lab', 'code': 'KCS655', 'credits': 1, 'lectures_per_week': 2, 'is_lab': True, 'lab_duration': 2},
        {'name': 'Personality Development', 'code': 'KNC601', 'credits': 1, 'lectures_per_week': 1, 'is_lab': False},
    ],
    8: [  # Semester 8
        {'name': 'Machine Learning', 'code': 'KCS801', 'credits': 3, 'lectures_per_week': 3, 'is_lab': False},
        {'name': 'ML Lab', 'code': 'KCS851', 'credits': 1, 'lectures_per_week': 2, 'is_lab': True, 'lab_duration': 2},
        {'name': 'Cloud Computing', 'code': 'KCS802', 'credits': 3, 'lectures_per_week': 3, 'is_lab': False},
        {'name': 'Cyber Security', 'code': 'KCS803', 'credits': 3, 'lectures_per_week': 3, 'is_lab': False},
        {'name': 'Blockchain Technology', 'code': 'KCS804', 'credits': 3, 'lectures_per_week': 3, 'is_lab': False},
        {'name': 'Major Project', 'code': 'KCS891', 'credits': 6, 'lectures_per_week': 6, 'is_lab': False},
        {'name': 'Seminar', 'code': 'KCS892', 'credits': 2, 'lectures_per_week': 2, 'is_lab': False},
    ],
}

# Faculty data (realistic Indian names and designations)
FACULTY_DATA = [
    # Senior Faculty
    {'name': 'Dr. Rajesh Kumar', 'rank': 'professor', 'specialization': 'Data Structures'},
    {'name': 'Dr. Priya Sharma', 'rank': 'professor', 'specialization': 'Database Management'},
    {'name': 'Dr. Amit Singh', 'rank': 'associate_professor', 'specialization': 'Operating Systems'},
    {'name': 'Dr. Neha Gupta', 'rank': 'associate_professor', 'specialization': 'Computer Networks'},
    {'name': 'Dr. Vikram Patel', 'rank': 'associate_professor', 'specialization': 'Machine Learning'},
    
    # Assistant Professors
    {'name': 'Mr. Arjun Verma', 'rank': 'assistant_professor', 'specialization': 'Physics'},
    {'name': 'Ms. Sneha Reddy', 'rank': 'assistant_professor', 'specialization': 'Mathematics'},
    {'name': 'Mr. Rahul Mehta', 'rank': 'assistant_professor', 'specialization': 'Programming'},
    {'name': 'Ms. Pooja Jain', 'rank': 'assistant_professor', 'specialization': 'Digital Logic'},
    {'name': 'Mr. Karan Khanna', 'rank': 'assistant_professor', 'specialization': 'Web Technologies'},
    {'name': 'Ms. Divya Agarwal', 'rank': 'assistant_professor', 'specialization': 'Software Engineering'},
    {'name': 'Mr. Rohan Shah', 'rank': 'assistant_professor', 'specialization': 'Cloud Computing'},
    
    # Lecturers
    {'name': 'Mr. Sanjay Yadav', 'rank': 'lecturer', 'specialization': 'Engineering Graphics'},
    {'name': 'Ms. Anjali Kapoor', 'rank': 'lecturer', 'specialization': 'Electrical Engineering'},
    {'name': 'Mr. Nikhil Desai', 'rank': 'lecturer', 'specialization': 'Theory of Computation'},
    {'name': 'Ms. Ritu Malhotra', 'rank': 'lecturer', 'specialization': 'Cyber Security'},
    {'name': 'Mr. Harsh Tiwari', 'rank': 'lecturer', 'specialization': 'Blockchain'},
    {'name': 'Ms. Simran Bose', 'rank': 'lecturer', 'specialization': 'Technical Communication'},
]

def seed_data():
    print("=" * 60)
    print("SEEDING AKTU B.TECH CSE DATA")
    print("=" * 60)
    
    # Create University
    print("\n1. Creating University...")
    university, _ = University.objects.get_or_create(
        name="AKTU Model Institute of Technology",
        defaults={}
    )
    print(f"   ✓ University: {university.name}")
    
    # Create HOD User
    print("\n2. Creating HOD User...")
    hod_user, created = User.objects.get_or_create(
        email="hod.cse@aktu.ac.in",
        defaults={
            'role': 'hod',
            'first_name': 'Dr. Suresh',
            'last_name': 'Kumar',
            'onboarding_completed': True
        }
    )
    if created:
        hod_user.set_password('password123')
        hod_user.save()
    print(f"   ✓ HOD: {hod_user.email}")
    
    # Create Department
    print("\n3. Creating Department...")
    department, _ = Department.objects.get_or_create(
        university=university,
        name="Computer Science & Engineering",
        defaults={
            'code': "CSE",
            'hod': hod_user
        }
    )
    print(f"   ✓ Department: {department.name}")
    
    # Create Course (B.Tech CSE)
    print("\n4. Creating Course...")
    course, _ = Course.objects.get_or_create(
        university=university,
        code="BTECHCSE",
        defaults={
            'name': "B.Tech Computer Science & Engineering",
            'duration_years': 4
        }
    )
    # Link course to department
    department.course = course
    department.save()
    print(f"   ✓ Course: {course.name}")
    
    # Create Subjects
    print("\n5. Creating Subjects...")
    all_subjects = {}
    for semester, subjects in AKTU_CSE_SUBJECTS.items():
        print(f"\n   Semester {semester}:")
        for sub_data in subjects:
            subject, created = Subject.objects.get_or_create(
                code=sub_data['code'],
                defaults={
                    'name': sub_data['name'],
                    'credits': sub_data['credits'],
                    'lectures_per_week': sub_data['lectures_per_week'],
                    'is_lab': sub_data['is_lab'],
                    'lab_duration': sub_data.get('lab_duration', 1)
                }
            )
            all_subjects[(semester, sub_data['code'])] = subject
            print(f"      {'✓ Created' if created else '✓ Exists'}: {subject.name}")
    
    # Create Faculty
    print("\n6. Creating Faculty...")
    faculty_list = []
    for idx, fac_data in enumerate(FACULTY_DATA, 1):
        email = f"{fac_data['name'].lower().replace(' ', '.').replace('dr.', '').replace('mr.', '').replace('ms.', '')}@aktu.ac.in"
        faculty, created = Faculty.objects.get_or_create(
            department=department,
            faculty_id=f"FAC{idx:03d}",
            defaults={
                'name': fac_data['name'],
                'email': email,
                'subject': fac_data['specialization'],
                'rank': fac_data['rank']
            }
        )
        faculty_list.append(faculty)
        
        # Create workload constraints
        FacultyWorkloadConstraints.objects.get_or_create(
            faculty=faculty,
            defaults={
                'min_hours_per_week': 10,
                'max_hours_per_week': 18,
                'preferred_hours_per_week': 14,
                'max_hours_per_day': 6,
                'max_consecutive_periods': 3,
                'on_leave': False
            }
        )
        print(f"   ✓ {faculty.name} ({faculty.rank})")
    
    # Create Rooms
    print("\n7. Creating Rooms...")
    rooms = []
    # Lecture Halls
    for i in range(1, 9):
        room, _ = Room.objects.get_or_create(
            code=f"LH-{i:02d}",
            defaults={
                'department': department,
                'capacity': 60,
                'room_type': 'Lecture'
            }
        )
        rooms.append(room)
    
    # Labs
    lab_names = ['Programming Lab', 'Data Structures Lab', 'OS Lab', 'DBMS Lab', 
                 'Networks Lab', 'Web Technologies Lab', 'ML Lab', 'Project Lab']
    for i, lab_name in enumerate(lab_names, 1):
        room, _ = Room.objects.get_or_create(
            code=f"LAB-{i:02d}",
            defaults={
                'department': department,
                'capacity': 30,
                'room_type': 'Lab'
            }
        )
        rooms.append(room)
    
    print(f"   ✓ Created {len(rooms)} rooms (8 Lecture Halls + 8 Labs)")
    
    # Create Batches (2 sections each for Year 1-4)
    print("\n8. Creating Batches...")
    batches = []
    for year in range(1, 5):
        for section in ['A', 'B']:
            batch, created = Batch.objects.get_or_create(
                department=department,
                code=f"Y{year}-CSE-{section}",
                defaults={
                    'program': 'B.Tech',
                    'year': year,
                    'section': section,
                    'student_count': 60 if section == 'A' else 58,
                    'course': course,  # Link to course for curriculum lookup
                    'university': university
                }
            )
            # Update existing batches to have course link
            if not created and not batch.course:
                batch.course = course
                batch.university = university
                batch.save()
            batches.append(batch)
            print(f"   ✓ {batch.code} ({batch.student_count} students)")
    
    # Create Curriculum relationships (Course → Year → Semester → Subject)
    print("\n9. Creating Curriculum Mappings...")
    for year in range(1, 5):
        semester_number = year * 2  # Even semesters: 2, 4, 6, 8
        print(f"\n   Year {year} - Semester {semester_number}:")
        
        if semester_number in AKTU_CSE_SUBJECTS:
            for sub_data in AKTU_CSE_SUBJECTS[semester_number]:
                subject = all_subjects[(semester_number, sub_data['code'])]
                
                # Create curriculum entry
                # Note: semester field in Curriculum is 1 or 2 (for odd/even), not absolute semester number
                semester_type = 2  # Even semester (2, 4, 6, 8 are all "semester 2" of their year)
                
                curriculum, created = Curriculum.objects.get_or_create(
                    course=course,
                    year=year,
                    semester=semester_type,
                    subject=subject,
                    defaults={
                        'is_core': True,
                        'credits': sub_data['credits']
                    }
                )
                
                if created:
                    print(f"      ✓ {subject.name} → Year {year}, Sem {semester_type}")
    
    # Create FacultySubject mappings for convenience
    print("\n10. Creating Faculty-Subject Mappings...")
    faculty_subject_count = 0
    for semester, subjects in AKTU_CSE_SUBJECTS.items():
        for sub_data in subjects:
            subject = all_subjects[(semester, sub_data['code'])]
            
            # Match faculty to subjects based on specialization
            matching_faculty = [f for f in faculty_list if sub_data['name'].lower() in f.subject.lower() or 
                              sub_data['name'].split()[0].lower() in f.subject.lower()]
            if not matching_faculty:
                matching_faculty = [faculty_list[0]]  # Fallback to first faculty
            
            for faculty in matching_faculty[:2]:  # Assign up to 2 faculty per subject
                _, created = FacultySubject.objects.get_or_create(
                    faculty=faculty,
                    subject=subject
                )
                if created:
                    faculty_subject_count += 1
    
    print(f"   ✓ Created {faculty_subject_count} faculty-subject mappings")
    
    print("\n" + "=" * 60)
    print("SEED DATA CREATION COMPLETE!")
    print("=" * 60)
    print(f"\n📊 Summary:")
    print(f"   • University: {university.name}")
    print(f"   • Department: {department.name}")
    print(f"   • HOD: {hod_user.email} (password: password123)")
    print(f"   • Faculty: {len(faculty_list)} members")
    print(f"   • Batches: {len(batches)} (2 sections per year)")
    print(f"   • Subjects: {sum(len(subs) for subs in AKTU_CSE_SUBJECTS.values())} unique")
    print(f"   • Rooms: {len(rooms)} (Lecture Halls + Labs)")
    print(f"\n🎯 Ready to generate timetables for:")
    print(f"   • Semester 2 (Year 1)")
    print(f"   • Semester 4 (Year 2)")
    print(f"   • Semester 6 (Year 3)")
    print(f"   • Semester 8 (Year 4)")
    print("\n")

if __name__ == '__main__':
    seed_data()
