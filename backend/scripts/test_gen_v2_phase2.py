import os
import django
import sys

# Setup Django environment
sys.path.append('c:\\Users\\LavSarkari\\Desktop\\edugrid\\backend')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'edugrid_backend.settings')
django.setup()

from timetables.priority_queue_generator import PriorityQueueGenerator
from batches.models import Batch
from accounts.models import User

def test_generation_phase2():
    print("Starting Phase 2 test generation...")
    
    # Get some batches
    batches = Batch.objects.all()[:2]
    if not batches:
        print("No batches found!")
        return
        
    batch_ids = [b.id for b in batches]
    print(f"Generating for batches: {batch_ids}")
    
    config = {
        'working_days': ['Mon', 'Tue', 'Wed', 'Thu', 'Fri'],
        'lectures_per_day': 7,
        'batch_ids': batch_ids,
        'semester': 1
    }
    
    user = User.objects.first()
    generator = PriorityQueueGenerator(config, user)
    
    # Generate 3 candidates
    candidates = generator.generate(num_candidates=3)
    print(f"Generated {len(candidates)} candidates")
    
    for i, candidate in enumerate(candidates):
        print(f"\nCandidate {i+1}:")
        print(f"  Score: {candidate['score']}")
        print(f"  Report: {candidate.get('report')}")
        
        suggestions = generator.generate_suggestions(candidate)
        print(f"  Suggestions: {suggestions}")
        
    # Test Saving
    user = User.objects.first()
    if user and candidates:
        print(f"\nSaving best candidate for user: {user}")
        timetables = generator.save_candidate(candidates[0], user)
        print(f"Saved {len(timetables)} timetables")
        for t in timetables:
            print(f"  Timetable ID: {t.id}, Title: {t.title}")

if __name__ == "__main__":
    test_generation_phase2()
