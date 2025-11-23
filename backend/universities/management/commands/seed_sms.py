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

        # AKTU B.Tech CSE Subjects
        BTECH_CSE_SUBJECTS = {
            1: [
                {'code': 'KAS101', 'name': 'Engineering Mathematics-I', 'credits': 4, 'lectures': 4, 'is_lab': False},
                {'code': 'KAS102', 'name': 'Engineering Physics', 'credits': 4, 'lectures': 3, 'is_lab': False},
                {'code': 'KAS103', 'name': 'Engineering Chemistry', 'credits': 4, 'lectures': 3, 'is_lab': False},
                {'code': 'KES101', 'name': 'Basics of Electrical Engineering', 'credits': 3, 'lectures': 3, 'is_lab': False},
                {'code': 'KAS104', 'name': 'Physics Lab', 'credits': 2, 'lectures': 2, 'is_lab': True, 'lab_duration': 2},
                {'code': 'KAS105', 'name': 'Chemistry Lab', 'credits': 2, 'lectures': 2, 'is_lab': True, 'lab_duration': 2},
            ],
        }

        # BCA Subjects
        BCA_SUBJECTS = {
            1: [
                {'code': 'BCA101', 'name': 'Computer Fundamentals', 'credits': 4, 'lectures': 4, 'is_lab': False},
                {'code': 'BCA102', 'name': 'Programming in C', 'credits': 4, 'lectures': 3, 'is_lab': False},
                {'code': 'BCA103', 'name': 'Digital Electronics', 'credits': 3, 'lectures': 3, 'is_lab': False},
                {'code': 'BCA104', 'name': 'C Programming Lab', 'credits': 2, 'lectures': 2, 'is_lab': True, 'lab_duration': 2},
            ],
        }

        # Teachers
        TEACHERS = [
            {'name': 'Dr. Rajesh Kumar', 'email': 'rajesh.kumar@smslucknow.ac.in', 'rank': 'Professor', 'dept': 'CSE'},
            {'name': 'Dr. Priya Sharma', 'email': 'priya.sharma@smslucknow.ac.in', 'rank': 'Associate Professor', 'dept': 'CSE'},
            {'name': 'Prof. Amit Singh', 'email': 'amit.singh@smslucknow.ac.in', 'rank': 'Assistant Professor', 'dept': 'CSE'},
            {'name': 'Prof. Sunita Patel', 'email': 'sunita.patel@smslucknow.ac.in', 'rank': 'Lecturer', 'dept': 'BCA'},
            {'name': 'Dr. Manoj Tripathi', 'email': 'manoj.tripathi@smslucknow.ac.in', 'rank': 'Assistant Professor', 'dept': 'BCA'},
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

                # 4. Departments
                self.stdout.write("\n🏢 Creating Departments...")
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

                    dept = cse_dept if t['dept'] == 'CSE' else bca_dept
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
                    self.stdout.write(f"   ✓ {t['name']}")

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
