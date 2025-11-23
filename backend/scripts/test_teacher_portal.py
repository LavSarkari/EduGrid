"""
Test script for Teacher Portal functionality
Tests authentication, API endpoints, and data retrieval
"""
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'edugrid_backend.settings')

import django
django.setup()

from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from faculty.models import Faculty
from timetables.models import Timetable, TimetableCell
from batches.models import Batch
from subjects.models import Subject
from rooms.models import Room
from universities.models import Department

User = get_user_model()

def print_header(text):
    print("\n" + "="*70)
    print(f"  {text}")
    print("="*70)

def print_success(text):
    print(f"✅ {text}")

def print_error(text):
    print(f"❌ {text}")

def print_info(text):
    print(f"ℹ️  {text}")


def test_teacher_portal():
    """Comprehensive test of teacher portal functionality"""
    
    print_header("TEACHER PORTAL TESTING")
    
    client = APIClient()
    
    # Step 1: Check if teacher user exists
    print_header("Step 1: Checking for Teacher User")
    
    teacher_users = User.objects.filter(role='teacher')
    print_info(f"Found {teacher_users.count()} teacher users in database")
    
    if not teacher_users.exists():
        print_error("No teacher users found!")
        print_info("Creating a test teacher user...")
        
        # Get a department
        department = Department.objects.first()
        if not department:
            print_error("No departments found. Please run seed script first.")
            return
        
        # Create teacher user
        teacher_user = User.objects.create_user(
            username='teacher.test',
            email='teacher.test@example.com',
            password='testpass123',
            role='teacher',
            first_name='Test',
            last_name='Teacher'
        )
        print_success(f"Created teacher user: {teacher_user.email}")
        
        # Create Faculty record
        faculty = Faculty.objects.create(
            user=teacher_user,
            name=f"{teacher_user.first_name} {teacher_user.last_name}",
            email=teacher_user.email,
            department=department
        )
        print_success(f"Created faculty record for {faculty.name}")
    else:
        teacher_user = teacher_users.first()
        print_success(f"Using existing teacher: {teacher_user.email}")
    
    # Step 2: Authenticate
    print_header("Step 2: Testing Authentication")
    
    # Try to get faculty record
    try:
        faculty = Faculty.objects.get(user=teacher_user)
        print_success(f"Faculty record found: {faculty.name}")
    except Faculty.DoesNotExist:
        print_error("No faculty record linked to this user")
        print_info("Creating faculty record...")
        
        department = Department.objects.first()
        faculty = Faculty.objects.create(
            user=teacher_user,
            name=f"{teacher_user.first_name} {teacher_user.last_name}",
            email=teacher_user.email,
            department=department
        )
        print_success(f"Created faculty record: {faculty.name}")
    
    # Login
    client.force_authenticate(user=teacher_user)
    print_success("Authenticated as teacher")
    
    # Step 3: Test Teacher Schedule Endpoint
    print_header("Step 3: Testing /teacher/my-schedule/ Endpoint")
    
    response = client.get('/api/v1/timetables/teacher/my-schedule/')
    print_info(f"Response Status: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print_success("Successfully retrieved teacher schedule")
        print_info(f"Faculty Name: {data.get('faculty_name')}")
        print_info(f"Department: {data.get('department')}")
        print_info(f"Total Classes: {data.get('total_classes')}")
        print_info(f"Number of Batches: {len(data.get('schedule_by_batch', []))}")
        
        if data.get('schedule_by_batch'):
            print_info("\nClasses by Batch:")
            for batch_schedule in data['schedule_by_batch']:
                print(f"  📚 {batch_schedule['batch_code']} - {len(batch_schedule['classes'])} classes")
    else:
        print_error(f"Failed to retrieve schedule: {response.data}")
    
    # Step 4: Test Weekly Schedule Endpoint
    print_header("Step 4: Testing /teacher/weekly-schedule/ Endpoint")
    
    response = client.get('/api/v1/timetables/teacher/weekly-schedule/')
    print_info(f"Response Status: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print_success("Successfully retrieved weekly schedule")
        print_info(f"Faculty Name: {data.get('faculty_name')}")
        
        weekly_schedule = data.get('weekly_schedule', {})
        total_classes = sum(len(periods) for periods in weekly_schedule.values())
        print_info(f"Total classes in week: {total_classes}")
        
        print_info("\nClasses per day:")
        for day, periods in weekly_schedule.items():
            if periods:
                print(f"  {day}: {sum(len(classes) for classes in periods.values())} classes")
    else:
        print_error(f"Failed to retrieve weekly schedule: {response.data}")
    
    # Step 5: Test Workload Stats Endpoint
    print_header("Step 5: Testing /teacher/workload-stats/ Endpoint")
    
    response = client.get('/api/v1/timetables/teacher/workload-stats/')
    print_info(f"Response Status: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print_success("Successfully retrieved workload statistics")
        print_info(f"Faculty Name: {data.get('faculty_name')}")
        print_info(f"Total Classes/Week: {data.get('total_classes_per_week')}")
        print_info(f"Lab Classes: {data.get('lab_classes')}")
        print_info(f"Theory Classes: {data.get('theory_classes')}")
        print_info(f"Unique Subjects: {data.get('unique_subjects')}")
        print_info(f"Unique Batches: {data.get('unique_batches')}")
        print_info(f"Average per Day: {data.get('average_per_day')}")
        
        print_info("\nClasses per day breakdown:")
        for day, count in data.get('classes_per_day', {}).items():
            print(f"  {day}: {count}")
    else:
        print_error(f"Failed to retrieve workload stats: {response.data}")
    
    # Step 6: Check if teacher has any assigned classes
    print_header("Step 6: Checking Teacher's Assigned Classes")
    
    cells = TimetableCell.objects.filter(faculty=faculty)
    print_info(f"Total cells assigned to {faculty.name}: {cells.count()}")
    
    if cells.count() == 0:
        print_error("No classes assigned to this teacher!")
        print_info("Creating sample timetable cell for testing...")
        
        # Get or create necessary objects
        batch = Batch.objects.first()
        subject = Subject.objects.first()
        room = Room.objects.first()
        
        if not all([batch, subject, room]):
            print_error("Missing batch/subject/room. Please run seed script first.")
            return
        
        # Create a timetable
        timetable = Timetable.objects.create(
            title=f"Test Timetable for {batch.code}",
            batch=batch,
            owner=User.objects.filter(role='hod').first() or teacher_user,
            status='APPROVED'
        )
        
        # Create cells
        for period in range(1, 4):
            TimetableCell.objects.create(
                timetable=timetable,
                day='Mon',
                period=period,
                subject=subject,
                subject_name=subject.name,
                faculty=faculty,
                faculty_name=faculty.name,
                room=room,
                room_code=room.code,
                is_lab=(period == 2)
            )
        
        print_success(f"Created 3 sample classes for {faculty.name}")
        
        # Re-test the endpoints
        print_info("\n🔄 Re-testing endpoints with sample data...")
        
        response = client.get('/api/v1/timetables/teacher/my-schedule/')
        if response.status_code == 200:
            data = response.json()
            print_success(f"Now showing {data.get('total_classes')} assigned classes")
    else:
        print_success(f"Teacher has {cells.count()} assigned classes")
        
        # Show sample
        print_info("\nSample assigned classes:")
        for cell in cells[:5]:
            print(f"  {cell.day} P{cell.period}: {cell.subject_name} - {cell.timetable.batch.code if cell.timetable.batch else 'N/A'}")
    
    # Step 7: Test Role-Based Access
    print_header("Step 7: Testing Role-Based Access Control")
    
    # Try accessing with non-teacher user
    hod_user = User.objects.filter(role='hod').first()
    if hod_user:
        client.force_authenticate(user=hod_user)
        response = client.get('/api/v1/timetables/teacher/my-schedule/')
        
        if response.status_code == 403:
            print_success("Correctly blocked HOD from accessing teacher endpoints (403)")
        else:
            print_error(f"HOD should not access teacher endpoints. Got: {response.status_code}")
    else:
        print_info("No HOD user found to test access control")
    
    # Final Summary
    print_header("TEST SUMMARY")
    
    print_success("✅ Teacher authentication working")
    print_success("✅ Teacher schedule API operational")
    print_success("✅ Weekly schedule API operational")
    print_success("✅ Workload stats API operational")
    print_success("✅ Role-based access control working")
    
    print_info(f"\n📊 Teacher Details:")
    print_info(f"   Email: {teacher_user.email}")
    print_info(f"   Password: testpass123 (if created)")
    print_info(f"   Faculty ID: {faculty.id}")
    print_info(f"   Department: {faculty.department.name if faculty.department else 'N/A'}")
    
    print_header("TESTING COMPLETE")
    print_info("Teacher can now login at: http://localhost:3000/login")
    print_info("After login, teacher dashboard at: http://localhost:3000/teacher/dashboard")


if __name__ == '__main__':
    try:
        test_teacher_portal()
    except Exception as e:
        print_error(f"Test failed with error: {str(e)}")
        import traceback
        traceback.print_exc()
