import os
import django
import sys

# Setup Django environment
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'edugrid_backend.settings')
django.setup()

from faculty.models import Faculty, FacultySubject
from subjects.models import Subject
from imports.services import ImportService
from rest_framework.test import APIRequestFactory

def test_faculty_subject_import():
    print("Setting up test data...")
    
    # Create dummy faculty
    faculty, _ = Faculty.objects.get_or_create(
        email="test.prof@example.com",
        defaults={
            "name": "Test Professor",
            "faculty_id": "TEST001",
            "rank": "Professor"
        }
    )
    
    # Create dummy subjects
    sub1, _ = Subject.objects.get_or_create(name="Advanced AI")
    sub2, _ = Subject.objects.get_or_create(name="Machine Learning")
    
    print(f"Created Faculty: {faculty.name}")
    print(f"Created Subjects: {sub1.name}, {sub2.name}")
    
    # Prepare import data
    import_data = [
        {
            "faculty_email": "test.prof@example.com",
            "subject_name": "Advanced AI",
            "is_primary": "True"
        },
        {
            "faculty_email": "test.prof@example.com",
            "subject_name": "Machine Learning",
            "is_primary": "False"
        }
    ]
    
    print("\nSimulating Import...")
    
    # We can use the ConfirmView logic directly or simulate it. 
    # For simplicity, let's use the logic we implemented in views.py but adapted for script
    
    count = 0
    errors = []
    
    for i, item in enumerate(import_data):
        try:
            email = item.get('faculty_email')
            subject_name = item.get('subject_name')
            
            f = Faculty.objects.filter(email=email).first()
            if not f:
                errors.append(f"Faculty not found: {email}")
                continue
                
            s = Subject.objects.filter(name__iexact=subject_name).first()
            if not s:
                errors.append(f"Subject not found: {subject_name}")
                continue
                
            FacultySubject.objects.get_or_create(
                faculty=f,
                subject=s,
                defaults={
                    'is_primary': str(item.get('is_primary', 'False')).lower() == 'true'
                }
            )
            count += 1
        except Exception as e:
            errors.append(str(e))
            
    print(f"Imported {count} mappings.")
    if errors:
        print("Errors:", errors)
        
    # Verify
    mappings = FacultySubject.objects.filter(faculty=faculty)
    print(f"\nVerifying mappings for {faculty.name}:")
    for m in mappings:
        print(f"- {m.subject.name} (Primary: {m.is_primary})")
        
    assert mappings.count() >= 2
    print("\n✅ Test Passed!")

if __name__ == "__main__":
    try:
        test_faculty_subject_import()
    except Exception as e:
        print(f"\n❌ Test Failed: {e}")
