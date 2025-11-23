"""
Django management command to initialize database with sample data
"""
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from universities.models import University, Course, Department
from faculty.models import Faculty
from rooms.models import Room
from batches.models import Batch
from subjects.models import Subject

User = get_user_model()


class Command(BaseCommand):
    help = 'Initialize database with sample data'

    def handle(self, *args, **options):
        self.stdout.write('Initializing database...')
        
        # Create super admin
        if not User.objects.filter(email='superadmin@edugrid.com').exists():
            User.objects.create_superuser(
                username='superadmin',
                email='superadmin@edugrid.com',
                password='superadmin123',
                role='super_admin',
                first_name='Super',
                last_name='Admin',
                onboarding_completed=True
            )
            self.stdout.write(self.style.SUCCESS('✓ Created super admin user'))
        else:
            self.stdout.write(self.style.WARNING('Super admin user already exists'))
        
        # Create university admin
        if not User.objects.filter(email='admin@college.edu').exists():
            uni_admin = User.objects.create_user(
                username='uniadmin',
                email='admin@college.edu',
                password='admin123',
                role='university_admin',
                first_name='University',
                last_name='Admin',
                onboarding_completed=True
            )
            self.stdout.write(self.style.SUCCESS('✓ Created university admin user'))
        else:
            uni_admin = User.objects.get(email='admin@college.edu')
            self.stdout.write(self.style.WARNING('University admin already exists'))
        
        # Create university
        if University.objects.count() == 0:
            university = University.objects.create(
                name='Sample University',
                code='SU001',
                admin=uni_admin,
                contact_email='contact@sampleuniversity.edu',
                is_active=True
            )
            uni_admin.university = university
            uni_admin.save()
            self.stdout.write(self.style.SUCCESS('✓ Created sample university'))
        else:
            university = University.objects.first()
            self.stdout.write(self.style.WARNING('University already exists'))
        
        # Create course
        if Course.objects.count() == 0:
            course = Course.objects.create(
                university=university,
                name='B.Tech Computer Science',
                code='BTECH-CSE',
                duration_years=4,
                is_active=True
            )
            self.stdout.write(self.style.SUCCESS('✓ Created sample course'))
        else:
            course = Course.objects.first()
            self.stdout.write(self.style.WARNING('Course already exists'))
        
        # Create HoD user
        if not User.objects.filter(email='hod@college.edu').exists():
            hod_user = User.objects.create_user(
                username='hod',
                email='hod@college.edu',
                password='hod123',
                role='hod',
                first_name='Head',
                last_name='Department',
                university_id=university.id,
                onboarding_completed=False  # Will complete onboarding
            )
            self.stdout.write(self.style.SUCCESS('✓ Created HoD user'))
        else:
            hod_user = User.objects.get(email='hod@college.edu')
            self.stdout.write(self.style.WARNING('HoD user already exists'))
        
        # Create department
        if Department.objects.count() == 0:
            department = Department.objects.create(
                university=university,
                course=course,
                name='Computer Science Department',
                code='CSE',
                hod=hod_user,
                is_active=True
            )
            self.stdout.write(self.style.SUCCESS('✓ Created sample department'))
        else:
            department = Department.objects.first()
            self.stdout.write(self.style.WARNING('Department already exists'))
        
        # Create teacher user
        if not User.objects.filter(email='teacher@college.edu').exists():
            User.objects.create_user(
                username='teacher',
                email='teacher@college.edu',
                password='teacher123',
                role='teacher',
                first_name='Teacher',
                last_name='User',
                university_id=university.id,
                onboarding_completed=True
            )
            self.stdout.write(self.style.SUCCESS('✓ Created teacher user'))
        else:
            self.stdout.write(self.style.WARNING('Teacher user already exists'))
        
        # Create sample faculty
        if Faculty.objects.count() == 0:
            sample_faculty = [
                Faculty(faculty_id='FAC001', name='Dr. A. Sharma', rank='professor', department_id=department.id, email='a.sharma@college.edu', subject='Operating Systems'),
                Faculty(faculty_id='FAC002', name='Prof. R. Iyer', rank='associate_professor', department_id=department.id, email='r.iyer@college.edu', subject='Data Structures'),
                Faculty(faculty_id='FAC003', name='Dr. S. Banerjee', rank='assistant_professor', department_id=department.id, email='s.banerjee@college.edu', subject='Discrete Maths'),
                Faculty(faculty_id='FAC004', name='Prof. K. Rao', rank='associate_professor', department_id=department.id, email='k.rao@college.edu', subject='DBMS'),
                Faculty(faculty_id='FAC005', name='Dr. N. Singh', rank='assistant_professor', department_id=department.id, email='n.singh@college.edu', subject='Computer Networks'),
            ]
            Faculty.objects.bulk_create(sample_faculty)
            self.stdout.write(self.style.SUCCESS('✓ Created sample faculty'))
        else:
            self.stdout.write(self.style.WARNING('Faculty already exists'))
        
        # Create sample rooms
        if Room.objects.count() == 0:
            sample_rooms = [
                Room(code='R101', capacity=60, room_type='Lecture', department_id=department.id, university_id=university.id, is_shared=False),
                Room(code='R203', capacity=45, room_type='Lecture', department_id=department.id, university_id=university.id, is_shared=False),
                Room(code='LAB-1', capacity=30, room_type='Lab', department_id=department.id, university_id=university.id, is_shared=False),
                Room(code='LAB-2', capacity=30, room_type='Lab', department_id=department.id, university_id=university.id, is_shared=False),
                Room(code='AUD-1', capacity=200, room_type='Lecture', university_id=university.id, is_shared=True),  # Shared auditorium
            ]
            Room.objects.bulk_create(sample_rooms)
            self.stdout.write(self.style.SUCCESS('✓ Created sample rooms'))
        else:
            self.stdout.write(self.style.WARNING('Rooms already exist'))
        
        # Create sample batches
        if Batch.objects.count() == 0:
            sample_batches = [
                Batch(code='CSE-1', program='B.Tech CSE', year=3, section='A', department_id=department.id, course_id=course.id, student_count=60),
                Batch(code='CSE-2', program='B.Tech CSE', year=3, section='B', department_id=department.id, course_id=course.id, student_count=55),
                Batch(code='CSE-3', program='B.Tech CSE', year=2, section='C', department_id=department.id, course_id=course.id, student_count=50),
            ]
            Batch.objects.bulk_create(sample_batches)
            self.stdout.write(self.style.SUCCESS('✓ Created sample batches'))
        else:
            self.stdout.write(self.style.WARNING('Batches already exist'))
        
        # Create sample subjects
        if Subject.objects.count() == 0:
            sample_subjects = [
                Subject(name='Operating Systems', code='CS301'),
                Subject(name='Data Structures', code='CS302'),
                Subject(name='Discrete Maths', code='CS303'),
                Subject(name='DBMS', code='CS304'),
                Subject(name='Computer Networks', code='CS305'),
                Subject(name='Software Engineering', code='CS306'),
            ]
            Subject.objects.bulk_create(sample_subjects)
            self.stdout.write(self.style.SUCCESS('✓ Created sample subjects'))
        else:
            self.stdout.write(self.style.WARNING('Subjects already exist'))
        
        self.stdout.write(self.style.SUCCESS('\n✓ Database initialization complete!'))
        self.stdout.write(self.style.SUCCESS('\nDefault credentials:'))
        self.stdout.write(self.style.SUCCESS('  Super Admin: superadmin@edugrid.com / superadmin123'))
        self.stdout.write(self.style.SUCCESS('  University Admin: admin@college.edu / admin123'))
        self.stdout.write(self.style.SUCCESS('  HoD: hod@college.edu / hod123'))
        self.stdout.write(self.style.SUCCESS('  Teacher: teacher@college.edu / teacher123'))
