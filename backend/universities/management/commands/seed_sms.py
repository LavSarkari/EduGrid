from django.core.management.base import BaseCommand
from django.db import transaction
from accounts.models import User
from universities.models import University, Course, Department
from batches.models import Batch
from subjects.models import Subject
from rooms.models import Room
from faculty.models import Faculty
import random


class Command(BaseCommand):
    help = 'Seeds database with SMS Lucknow realistic data'

    def handle(self, *args, **options):
        self.stdout.write("🚀 Starting SMS Lucknow Data Seed...")
        self.stdout.write("=" * 60)

        # AKTU B.Tech CSE Subjects (All 8 Semesters)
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
            5: [
                {'code': 'KCS501', 'name': 'Design and Analysis of Algorithms', 'credits': 4, 'lectures': 3, 'is_lab': False},
                {'code': 'KCS502', 'name': 'Computer Networks', 'credits': 4, 'lectures': 3, 'is_lab': False},
                {'code': 'KCS503', 'name': 'Software Engineering', 'credits': 3, 'lectures': 3, 'is_lab': False},
                {'code': 'KCS504', 'name': 'Microprocessors', 'credits': 3, 'lectures': 3, 'is_lab': False},
                {'code': 'KCS505', 'name': 'Algorithms Lab', 'credits': 2, 'lectures': 2, 'is_lab': True, 'lab_duration': 2},
                {'code': 'KCS506', 'name': 'Computer Networks Lab', 'credits': 2, 'lectures': 2, 'is_lab': True, 'lab_duration': 2},
            ],
            6: [
                {'code': 'KCS601', 'name': 'Compiler Design', 'credits': 4, 'lectures': 3, 'is_lab': False},
                {'code': 'KCS602', 'name': 'Web Technologies', 'credits': 4, 'lectures': 3, 'is_lab': False},
                {'code': 'KCS603', 'name': 'Artificial Intelligence', 'credits': 3, 'lectures': 3, 'is_lab': False},
                {'code': 'KCS604', 'name': 'Python Programming', 'credits': 3, 'lectures': 3, 'is_lab': False},
                {'code': 'KCS605', 'name': 'Web Technologies Lab', 'credits': 2, 'lectures': 2, 'is_lab': True, 'lab_duration': 2},
                {'code': 'KCS606', 'name': 'Python Lab', 'credits': 2, 'lectures': 2, 'is_lab': True, 'lab_duration': 2},
            ],
            7: [
                {'code': 'KCS701', 'name': 'Machine Learning', 'credits': 4, 'lectures': 3, 'is_lab': False},
                {'code': 'KCS702', 'name': 'Cloud Computing', 'credits': 4, 'lectures': 3, 'is_lab': False},
                {'code': 'KCS703', 'name': 'Information Security', 'credits': 3, 'lectures': 3, 'is_lab': False},
                {'code': 'KCSPE01', 'name': 'Elective-I', 'credits': 3, 'lectures': 3, 'is_lab': False},
                {'code': 'KCS704', 'name': 'Machine Learning Lab', 'credits': 2, 'lectures': 2, 'is_lab': True, 'lab_duration': 2},
            ],
            8: [
                {'code': 'KCS801', 'name': 'Big Data Analytics', 'credits': 4, 'lectures': 3, 'is_lab': False},
                {'code': 'KCS802', 'name': 'Blockchain Technology', 'credits': 3, 'lectures': 3, 'is_lab': False},
                {'code': 'KCSPE02', 'name': 'Elective-II', 'credits': 3, 'lectures': 3, 'is_lab': False},
                {'code': 'KCSPE03', 'name': 'Elective-III', 'credits': 3, 'lectures': 3, 'is_lab': False},
                {'code': 'KCS803', 'name': 'Major Project', 'credits': 4, 'lectures': 2, 'is_lab': True, 'lab_duration': 4},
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
            3: [
                {'code': 'BCA301', 'name': 'Object Oriented Programming', 'credits': 4, 'lectures': 3, 'is_lab': False},
                {'code': 'BCA302', 'name': 'Operating Systems', 'credits': 4, 'lectures': 3, 'is_lab': False},
                {'code': 'BCA303', 'name': 'Computer Networks', 'credits': 3, 'lectures': 3, 'is_lab': False},
                {'code': 'BCA304', 'name': 'Discrete Mathematics', 'credits': 3, 'lectures': 3, 'is_lab': False},
                {'code': 'BCA305', 'name': 'OOP Lab', 'credits': 2, 'lectures': 2, 'is_lab': True, 'lab_duration': 2},
            ],
            4: [
                {'code': 'BCA401', 'name': 'Software Engineering', 'credits': 4, 'lectures': 3, 'is_lab': False},
                {'code': 'BCA402', 'name': 'Java Programming', 'credits': 4, 'lectures': 3, 'is_lab': False},
                {'code': 'BCA403', 'name': 'Computer Graphics', 'credits': 3, 'lectures': 3, 'is_lab': False},
                {'code': 'BCA404', 'name': 'Numerical Methods', 'credits': 3, 'lectures': 3, 'is_lab': False},
                {'code': 'BCA405', 'name': 'Java Lab', 'credits': 2, 'lectures': 2, 'is_lab': True, 'lab_duration': 2},
                {'code': 'BCA406', 'name': 'Graphics Lab', 'credits': 2, 'lectures': 2, 'is_lab': True, 'lab_duration': 2},
            ],
            5: [
                {'code': 'BCA501', 'name': 'Python Programming', 'credits': 4, 'lectures': 3, 'is_lab': False},
                {'code': 'BCA502', 'name': 'Cloud Computing', 'credits': 4, 'lectures': 3, 'is_lab': False},
                {'code': 'BCA503', 'name': 'Mobile Application Development', 'credits': 3, 'lectures': 3, 'is_lab': False},
                {'code': 'BCA504', 'name': 'Cyber Security', 'credits': 3, 'lectures': 3, 'is_lab': False},
                {'code': 'BCA505', 'name': 'Python Lab', 'credits': 2, 'lectures': 2, 'is_lab': True, 'lab_duration': 2},
            ],
            6: [
                {'code': 'BCA601', 'name': 'Artificial Intelligence', 'credits': 4, 'lectures': 3, 'is_lab': False},
                {'code': 'BCA602', 'name': 'Machine Learning', 'credits': 4, 'lectures': 3, 'is_lab': False},
                {'code': 'BCA603', 'name': 'E-Commerce', 'credits': 3, 'lectures': 3, 'is_lab': False},
                {'code': 'BCA604', 'name': 'Project Work', 'credits': 4, 'lectures': 2, 'is_lab': True, 'lab_duration': 4},
            ],
        }

        # Teachers (35 total for full coverage)
        TEACHERS = [
            # CSE Department (12 teachers)
            {'name': 'Dr. Rajesh Kumar', 'email': 'rajesh.kumar@smslucknow.ac.in', 'rank': 'Professor', 'dept': 'CSE'},
            {'name': 'Dr. Priya Sharma', 'email': 'priya.sharma@smslucknow.ac.in', 'rank': 'Associate Professor', 'dept': 'CSE'},
            {'name': 'Prof. Amit Singh', 'email': 'amit.singh@smslucknow.ac.in', 'rank': 'Assistant Professor', 'dept': 'CSE'},
            {'name': 'Dr. Sneha Verma', 'email': 'sneha.verma@smslucknow.ac.in', 'rank': 'Assistant Professor', 'dept': 'CSE'},
            {'name': 'Prof. Rahul Gupta', 'email': 'rahul.gupta@smslucknow.ac.in', 'rank': 'Lecturer', 'dept': 'CSE'},
            {'name': 'Dr. Anita Yadav', 'email': 'anita.yadav@smslucknow.ac.in', 'rank': 'Associate Professor', 'dept': 'CSE'},
            {'name': 'Prof. Vikram Malhotra', 'email': 'vikram.m@smslucknow.ac.in', 'rank': 'Lecturer', 'dept': 'CSE'},
            {'name': 'Dr. Kavita Jain', 'email': 'kavita.jain@smslucknow.ac.in', 'rank': 'Assistant Professor', 'dept': 'CSE'},
            {'name': 'Prof. Suresh Tiwari', 'email': 'suresh.tiwari@smslucknow.ac.in', 'rank': 'Lecturer', 'dept': 'CSE'},
            {'name': 'Dr. Pooja Saxena', 'email': 'pooja.saxena@smslucknow.ac.in', 'rank': 'Associate Professor', 'dept': 'CSE'},
            {'name': 'Prof. Arun Pandey', 'email': 'arun.pandey@smslucknow.ac.in', 'rank': 'Lecturer', 'dept': 'CSE'},
            {'name': 'Dr. Ritu Agarwal', 'email': 'ritu.agarwal@smslucknow.ac.in', 'rank': 'Assistant Professor', 'dept': 'CSE'},
            
            # ECE Department (8 teachers)
            {'name': 'Dr. Vijay Mishra', 'email': 'vijay.mishra@smslucknow.ac.in', 'rank': 'Professor', 'dept': 'ECE'},
            {'name': 'Prof. Neha Tiwari', 'email': 'neha.tiwari@smslucknow.ac.in', 'rank': 'Assistant Professor', 'dept': 'ECE'},
            {'name': 'Dr. Sanjay Dubey', 'email': 'sanjay.dubey@smslucknow.ac.in', 'rank': 'Associate Professor', 'dept': 'ECE'},
            {'name': 'Prof. Anjali Srivastava', 'email': 'anjali.s@smslucknow.ac.in', 'rank': 'Lecturer', 'dept': 'ECE'},
            {'name': 'Dr. Manish Rao', 'email': 'manish.rao@smslucknow.ac.in', 'rank': 'Assistant Professor', 'dept': 'ECE'},
            {'name': 'Prof. Sakshi Chaudhary', 'email': 'sakshi.c@smslucknow.ac.in', 'rank': 'Lecturer', 'dept': 'ECE'},
            {'name': 'Dr. Nitin Verma', 'email': 'nitin.verma@smslucknow.ac.in', 'rank': 'Associate Professor', 'dept': 'ECE'},
            {'name': 'Prof. Divya Rajput', 'email': 'divya.rajput@smslucknow.ac.in', 'rank': 'Lecturer', 'dept': 'ECE'},
            
            # ME Department (8 teachers)
            {'name': 'Dr. Deepak Pandey', 'email': 'deepak.pandey@smslucknow.ac.in', 'rank': 'Professor', 'dept': 'ME'},
            {'name': 'Prof. Kavita Srivastava', 'email': 'kavita.sri@smslucknow.ac.in', 'rank': 'Assistant Professor', 'dept': 'ME'},
            {'name': 'Dr. Ramesh Thakur', 'email': 'ramesh.thakur@smslucknow.ac.in', 'rank': 'Associate Professor', 'dept': 'ME'},
            {'name': 'Prof. Geeta Mishra', 'email': 'geeta.mishra@smslucknow.ac.in', 'rank': 'Lecturer', 'dept': 'ME'},
            {'name': 'Dr. Prakash Joshi', 'email': 'prakash.joshi@smslucknow.ac.in', 'rank': 'Assistant Professor', 'dept': 'ME'},
            {'name': 'Prof. Swati Tripathi', 'email': 'swati.tripathi@smslucknow.ac.in', 'rank': 'Lecturer', 'dept': 'ME'},
            {'name': 'Dr. Ashish Kumar', 'email': 'ashish.kumar@smslucknow.ac.in', 'rank': 'Associate Professor', 'dept': 'ME'},
            {'name': 'Prof. Rekha Dwivedi', 'email': 'rekha.d@smslucknow.ac.in', 'rank': 'Lecturer', 'dept': 'ME'},
            
            # BCA Department (7 teachers)
            {'name': 'Prof. Sunita Patel', 'email': 'sunita.patel@smslucknow.ac.in', 'rank': 'Lecturer', 'dept': 'BCA'},
            {'name': 'Dr. Manoj Tripathi', 'email': 'manoj.tripathi@smslucknow.ac.in', 'rank': 'Assistant Professor', 'dept': 'BCA'},
            {'name': 'Prof. Anjali Mishra', 'email': 'anjali.mishra@smslucknow.ac.in', 'rank': 'Lecturer', 'dept': 'BCA'},
            {'name': 'Dr. Vikas Sharma', 'email': 'vikas.sharma@smslucknow.ac.in', 'rank': 'Associate Professor', 'dept': 'BCA'},
            {'name': 'Prof. Nisha Gupta', 'email': 'nisha.gupta@smslucknow.ac.in', 'rank': 'Lecturer', 'dept': 'BCA'},
            {'name': 'Dr. Saurabh Singh', 'email': 'saurabh.singh@smslucknow.ac.in', 'rank': 'Assistant Professor', 'dept': 'BCA'},
            {'name': 'Prof. Priyanka Yadav', 'email': 'priyanka.yadav@smslucknow.ac.in', 'rank': 'Lecturer', 'dept': 'BCA'},
        ]

        FIRST_NAMES = ['Aarav', 'Vivaan', 'Aditya', 'Ananya', 'Diya', 'Saanvi']
        LAST_NAMES = ['Sharma', 'Verma', 'Kumar', 'Singh', 'Gupta', 'Patel']

        try:
            with transaction.atomic():
                # 1. University
                self.stdout.write("\n📚 Creating University...")
                university, _ = University.objects.get_or_create(
                    name="School of Management Sciences Lucknow",
                    defaults={
                        'code': 'SMSL',
                        'address': 'Rajesultanpur, Aliganj, Lucknow, Uttar Pradesh 226030',
                        'contact_email': 'info@smslucknow.ac.in',
                        'contact_phone': '+91-522-4007756'
                    }
                )
                self.stdout.write(f"   ✓ {university.name}")

                # 2. Admin
                self.stdout.write("\n👤 Creating Admin...")
                admin, created = User.objects.get_or_create(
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
                    admin.set_password('admin123')
                    admin.save()
                self.stdout.write("   ✓ admin@smslucknow.ac.in / admin123")

                # 3. Courses
                self.stdout.write("\n🎓 Creating Courses...")
                try:
                    btech, _ = Course.objects.get_or_create(
                        code='BTECH',
                        university=university,
                        defaults={
                            'name': 'Bachelor of Technology',
                            'duration_years': 4,
                            'description': 'AKTU Affiliated B.Tech Program'
                        }
                    )
                    self.stdout.write(f"   ✓ {btech.name}")

                    bca, _ = Course.objects.get_or_create(
                        code='BCA',
                        university=university,
                        defaults={
                            'name': 'Bachelor of Computer Applications',
                            'duration_years': 3,
                            'description': 'Professional BCA Program'
                        }
                    )
                    self.stdout.write(f"   ✓ {bca.name}")
                except Exception as e:
                    import traceback
                    self.stdout.write(self.style.ERROR(f"❌ Error creating courses: {e}"))
                    self.stdout.write(traceback.format_exc())
                    raise e

                # 4. Departments
                self.stdout.write("\n🏢 Creating Departments...")
                
                # CSE Department
                cse_hod, created = User.objects.get_or_create(
                    email='hod.cse@smslucknow.ac.in',
                    defaults={
                        'username': 'hod_cse',
                        'role': 'hod',
                        'first_name': 'Dr. Rakesh',
                        'last_name': 'Agarwal',
                        'university': university,
                        'course': btech
                    }
                )
                if created:
                    cse_hod.set_password('hod123')
                    cse_hod.save()

                cse_dept, _ = Department.objects.get_or_create(
                    code='CSE',
                    university=university,
                    defaults={'name': 'Computer Science & Engineering', 'course': btech, 'hod': cse_hod}
                )
                self.stdout.write(f"   ✓ CSE")

                # ECE Department
                ece_hod, created = User.objects.get_or_create(
                    email='hod.ece@smslucknow.ac.in',
                    defaults={
                        'username': 'hod_ece',
                        'role': 'hod',
                        'first_name': 'Dr. Suresh',
                        'last_name': 'Chandra',
                        'university': university,
                        'course': btech
                    }
                )
                if created:
                    ece_hod.set_password('hod123')
                    ece_hod.save()

                ece_dept, _ = Department.objects.get_or_create(
                    code='ECE',
                    university=university,
                    defaults={'name': 'Electronics & Communication Engineering', 'course': btech, 'hod': ece_hod}
                )
                self.stdout.write(f"   ✓ ECE")

                # ME Department
                me_hod, created = User.objects.get_or_create(
                    email='hod.me@smslucknow.ac.in',
                    defaults={
                        'username': 'hod_me',
                        'role': 'hod',
                        'first_name': 'Dr. Ashok',
                        'last_name': 'Kumar',
                        'university': university,
                        'course': btech
                    }
                )
                if created:
                    me_hod.set_password('hod123')
                    me_hod.save()

                me_dept, _ = Department.objects.get_or_create(
                    code='ME',
                    university=university,
                    defaults={'name': 'Mechanical Engineering', 'course': btech, 'hod': me_hod}
                )
                self.stdout.write(f"   ✓ ME")

                # BCA Department
                bca_hod, created = User.objects.get_or_create(
                    email='hod.bca@smslucknow.ac.in',
                    defaults={
                        'username': 'hod_bca',
                        'role': 'hod',
                        'first_name': 'Prof. Meera',
                        'last_name': 'Singh',
                        'university': university,
                        'course': bca
                    }
                )
                if created:
                    bca_hod.set_password('hod123')
                    bca_hod.save()

                bca_dept, _ = Department.objects.get_or_create(
                    code='BCA',
                    university=university,
                    defaults={'name': 'Computer Applications', 'course': bca, 'hod': bca_hod}
                )
                self.stdout.write(f"   ✓ BCA")

                # Store departments in dict for easy access
                departments = {
                    'CSE': cse_dept,
                    'ECE': ece_dept,
                    'ME': me_dept,
                    'BCA': bca_dept
                }

                # 5. Rooms
                self.stdout.write("\n🏫 Creating Rooms...")
                for i in range(1, 7):
                    room, _ = Room.objects.get_or_create(
                        code=f"CR-{i:02d}",
                        university=university,
                        defaults={
                            'room_type': 'Lecture',
                            'capacity': 50
                        }
                    )
                    self.stdout.write(f"   ✓ {room.code}")

                for i, lab_name in enumerate(['CL-1', 'CL-2', 'EL-1'], 1):
                    room, _ = Room.objects.get_or_create(
                        code=lab_name,
                        university=university,
                        defaults={
                            'room_type': 'Lab',
                            'capacity': 30
                        }
                    )
                    self.stdout.write(f"   ✓ {room.code}")

                # 6. Teachers
                self.stdout.write("\n👨‍🏫 Creating Faculty...")
                for t in TEACHERS:
                    user, created = User.objects.get_or_create(
                        email=t['email'],
                        defaults={
                            'username': t['email'].split('@')[0],
                            'role': 'teacher',
                            'first_name': t['name'].split()[0] if '.' not in t['name'].split()[0] else t['name'].split()[1],
                            'last_name': ' '.join(t['name'].split()[1:]),
                            'university': university
                        }
                    )
                    if created:
                        user.set_password('teacher123')
                        user.save()

                    dept = departments[t['dept']]
                    Faculty.objects.get_or_create(
                        user=user,
                        department=dept,
                        defaults={
                            'faculty_id': f"FAC{random.randint(100,999)}",
                            'name': t['name'],
                            'email': t['email'],
                            'rank': t['rank'],
                            'plain_text_password': 'teacher123'
                        }
                    )
                    self.stdout.write(f"   ✓ {t['name']} ({t['dept']})")

                # 7. Subjects
                self.stdout.write("\n📖 Creating Subjects...")
                for sem, subjects in BTECH_CSE_SUBJECTS.items():
                    for s in subjects:
                        subject, _ = Subject.objects.get_or_create(
                            code=s['code'],
                            university=university,
                            defaults={
                                'name': s['name'],
                                'credits': s['credits'],
                                'lectures_per_week': s['lectures'],
                                'is_lab': s['is_lab'],
                                'lab_duration': s.get('lab_duration', 2) if s['is_lab'] else 0
                            }
                        )
                        self.stdout.write(f"   ✓ {s['code']} - {s['name']}")

                for sem, subjects in BCA_SUBJECTS.items():
                    for s in subjects:
                        subject, _ = Subject.objects.get_or_create(
                            code=s['code'],
                            university=university,
                            defaults={
                                'name': s['name'],
                                'credits': s['credits'],
                                'lectures_per_week': s['lectures'],
                                'is_lab': s['is_lab'],
                                'lab_duration': s.get('lab_duration', 2) if s['is_lab'] else 0
                            }
                        )
                        self.stdout.write(f"   ✓ {s['code']} - {s['name']}")

                # 8. Batches (Students managed separately via admin)
                self.stdout.write("\n🎒 Creating Batches...")
                for section in ['A', 'B', 'C', 'D']:
                    batch, _ = Batch.objects.get_or_create(
                        code=f"CSE-{section}",
                        university=university,
                        defaults={
                            'program': 'B.Tech',
                            'course': btech,
                            'department': cse_dept,
                            'year': 1,
                            'section': section,
                            'student_count': 42
                        }
                    )
                    self.stdout.write(f"   ✓ CSE-{section} ({batch.student_count} students)")

                for section in ['A', 'B', 'C']:
                    batch, _ = Batch.objects.get_or_create(
                        code=f"BCA-{section}",
                        university=university,
                        defaults={
                            'program': 'BCA',
                            'course': bca,
                            'department': bca_dept,
                            'year': 1,
                            'section': section,
                            'student_count': 40
                        }
                    )
                    self.stdout.write(f"   ✓ BCA-{section} ({batch.student_count} students)")

                self.stdout.write("\n" + "=" * 60)
                self.stdout.write(self.style.SUCCESS('✅ SMS Lucknow Data Seed Complete!'))
                self.stdout.write("\n🔐 Credentials:")
                self.stdout.write("   Admin: admin@smslucknow.ac.in / admin123")
                self.stdout.write("   HOD CSE: hod.cse@smslucknow.ac.in / hod123")
                self.stdout.write("   HOD BCA: hod.bca@smslucknow.ac.in / hod123")
                self.stdout.write("   Teachers: [email] / teacher123")

        except Exception as e:
            self.stdout.write(self.style.ERROR(f'❌ Error: {e}'))
            raise
