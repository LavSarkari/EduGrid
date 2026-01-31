import os
import django
import sys

# Setup Django environment
sys.path.append('c:\\Users\\LavSarkari\\Desktop\\edugrid\\backend')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'edugrid_backend.settings')
django.setup()

from timetables.generator_v2 import TimetableGeneratorV2

def verify_fix():
    print("Verifying Generator Fix for Batch 2 (CSE-A)...")
    
    config = {
        'working_days': ['Mon', 'Tue', 'Wed', 'Thu', 'Fri'],
        'lectures_per_day': 7
    }
    
    # Generate for Batch 2
    generator = TimetableGeneratorV2([2], 1, config)
    candidates = generator.generate(num_candidates=1)
    
    if not candidates:
        print("No candidates generated!")
        return
        
    candidate = candidates[0]
    score = candidate['score']
    print(f"Score: {score}")
    
    # Check if grid is empty
    grid = candidate['grids'][2]
    filled_slots = 0
    for day in grid:
        for p in grid[day]:
            if grid[day][p] is not None:
                filled_slots += 1
                
    print(f"Filled Slots: {filled_slots}")
    
    if filled_slots == 0:
        print("FAIL: Grid is still empty!")
    else:
        print("SUCCESS: Grid has classes!")

if __name__ == "__main__":
    verify_fix()
