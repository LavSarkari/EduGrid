import os
import sys
import django

# Setup Django environment
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'edugrid_backend.settings')
django.setup()

from batches.models import Batch
from timetables.multi_generator import MultiTimetableGenerator
from timetables.models import Timetable

def test_variants():
    print("🚀 Testing Single-Algorithm Variants Generation...")
    
    # Get a test batch (e.g., CSE-A)
    batch = Batch.objects.first()
    if not batch:
        print("❌ No batches found. Please seed data first.")
        return

    print(f"   Target Batch: {batch.code}")
    
    from accounts.models import User
    user = User.objects.first()
    if not user:
        print("❌ No users found. Please create a user first.")
        return

    # Initialize generator
    multi_gen = MultiTimetableGenerator(
        batch=batch,
        semester=1,  # Hardcoded for test
        owner=user,
        config={'lectures_per_day': 7}
    )
    
    # Generate alternatives
    timetables = multi_gen.generate_alternatives(num_alternatives=4)
    
    print(f"\n📊 Generated {len(timetables)} variants:")
    for tt in timetables:
        print(f"   - ID: {tt.id} | Title: {tt.title}")
        
        # Check if they are actually different (simple check: first few cells)
        cells = tt.cells.all()[:3]
        cell_str = ", ".join([f"{c.day}-{c.period}:{c.subject.code}" for c in cells])
        print(f"     Sample: {cell_str}")

if __name__ == "__main__":
    test_variants()
