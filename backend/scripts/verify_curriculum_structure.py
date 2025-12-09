
import os
import sys
import django
import json

# Setup Django environment
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'edugrid_backend.settings')
django.setup()

from curriculum.models import Curriculum
from curriculum.serializers import CurriculumSerializer
from subjects.models import Subject

def verify_structure():
    print("--- Verifying Curriculum Serializer Structure ---")
    
    # Get first curriculum entry
    curr = Curriculum.objects.first()
    if not curr:
        print("No curriculum data found.")
        # Create dummy
        try:
            sub, _ = Subject.objects.get_or_create(name="Test Elective", code="TE101", is_elective=True)
            curr = Curriculum.objects.create(subject=sub, semester=1, year=1)
            print("Created dummy curriculum entry.")
        except Exception as e:
            print(f"Failed to create dummy data: {e}")
            return

    # Serialize
    serializer = CurriculumSerializer(curr)
    data = serializer.data
    
    # Inspect 'subject' field
    subject_data = data.get('subject')
    print(f"Serialized Data Keys: {list(data.keys())}")
    print(f"Subject Data Type: {type(subject_data)}")
    print(f"Subject Data Content: {subject_data}")
    
    if isinstance(subject_data, dict) and 'is_elective' in subject_data:
        print("\n✅ SUCCESS: Subject is nested and contains is_elective.")
    else:
        print("\n❌ FAILURE: Subject is NOT nested or missing is_elective.")

if __name__ == "__main__":
    verify_structure()
