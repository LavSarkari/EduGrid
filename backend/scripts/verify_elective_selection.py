
import os
import sys
import django

# Setup Django environment
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'edugrid_backend.settings')
django.setup()

from batches.models import Batch
from subjects.models import Subject
from timetables.priority_queue_generator import PriorityQueueGenerator
from timetables.priority_serializers import PriorityQueueConfigSerializer

def test_elective_selection():
    print("--- Testing Elective Selection Logic ---")
    
    # 1. Find a batch with electives in curriculum
    # For this test, we might need to rely on existing data or mock it.
    # Let's try to assume some data exists or create mock.
    
    # Mock Config
    config_data = {
        'batch_ids': [1], # Dummy
        'semester': 1,
        'working_days': ['Mon', 'Tue'],
        'lectures_per_day': 4,
        'selected_electives': [] # Empty first
    }
    
    # We need to instantate Generator and check _load_data
    # But _load_data hits DB.
    # Let's create a dummy batch and subjects if needed, or just inspect logically.
    
    # Better: Inspect the changes in `PriorityQueueGenerator.py` directly by reading it?
    # No, we want runtime verification.
    
    # Let's try to instantiate with a dummy config and see if it crashes.
    # We can't easily assert the filtering without controlling the DB data in this script.
    
    print("Verifying Generator accepts selected_electives param...")
    
    try:
        gen = PriorityQueueGenerator(config=config_data, owner=None)
        print("Generator instantiated successfully with selected_electives=[]")
        
        # Check if attribute exists
        if hasattr(gen, 'selected_electives'):
            print(f"gen.selected_electives: {gen.selected_electives}")
        else:
            print("FAILED: selected_electives attribute missing")
            return
            
        # Re-instantiate with values
        config_data['selected_electives'] = [101, 102]
        gen2 = PriorityQueueGenerator(config=config_data, owner=None)
        print(f"Generator instantiated with selected_electives=[101, 102]")
        print(f"gen2.selected_electives: {gen2.selected_electives}")
        
        print("\nSUCCESS: Generator structure accepts the new parameter.")
        
    except Exception as e:
        print(f"FAILED with error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_elective_selection()
