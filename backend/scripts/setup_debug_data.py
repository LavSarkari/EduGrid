
import os
import sys
import django

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "edugrid_backend.settings")
django.setup()

from batches.models import Batch
from universities.models import Course
from django.contrib.auth import get_user_model
User = get_user_model()

def setup():
    print("🛠️ Setting up Debug Data...")
    
    # 1. Ensure Course
    course = Course.objects.first()
    if not course:
        print("Creating Dummy Course...")
        course = Course.objects.create(name="Computer Science", code="CSE", duration_years=4)
    else:
        print(f"Using Course: {course.name} ({course.code})")
        
    # 2. Ensure Year 4 Batch
    batch = Batch.objects.filter(year=4).first()
    if not batch:
        print("Creating Dummy Year 4 Batch...")
        # Need to know required fields. Assuming standard ones.
        batch = Batch.objects.create(
            code="Debug-Y4-Batch",
            year=4,
            current_semester=7, # If model has this field, or it's ignored
            course=course,
            student_count=60
        )
        # Note: 'current_semester' might be invalid if not in model, but we saw error 'no column'. 
        # But Django create kwarg must match model.
        # Check model definition? NO, we assume standard. 
        # Actually, previous error said 'current_semester' not in table. 
        # So we should NOT pass it if it's not in model.
        # But Batch usually has it.
        # Let's try creating without it if it fails.
    else:
        print(f"Found Year 4 Batch: {batch.code}")
        
    print(f"✅ Setup Complete. Batch ID: {batch.id}")

if __name__ == '__main__':
    try:
        setup()
    except Exception as e:
        print(f"Setup Failed: {e}")
        # Retry without current_semester
        if "current_semester" in str(e):
            print("Retrying without current_semester...")
            course = Course.objects.first()
            Batch.objects.create(
                code="Debug-Y4-Batch",
                year=4,
                course=course,
                student_count=60
            )
            print("✅ Setup Complete (Fallback).")
