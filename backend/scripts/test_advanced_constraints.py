
import os
import sys
import django
import json

# Setup Django environment
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'edugrid_backend.settings')
django.setup()

from timetables.enhanced_generator import EnhancedTimetableGenerator
from batches.models import Batch
from subjects.models import Subject
from timetables.models import Timetable
from django.contrib.auth import get_user_model

User = get_user_model()

def test_advanced_constraints():
    print("🚀 Testing Advanced Timetable Constraints...")
    
    # 1. Setup Data
    try:
        # Get a batch (e.g., Y2-CS-A)
        batch = Batch.objects.filter(code='Y2-CS-A').first()
        if not batch:
            print("❌ Batch Y2-CS-A not found. Run seed_realistic_data.py first.")
            return
            
        print(f"   Using Batch: {batch.code}")
        
        # Get a user (HOD)
        hod = User.objects.filter(role='hod').first()
        if not hod:
            print("❌ No HOD found.")
            return
            
        from curriculum.models import Curriculum
        
        # Get subjects for this batch/semester
        curriculum_entries = Curriculum.objects.filter(
            course=batch.course,
            year=batch.year,
            semester=1
        ).select_related('subject')
        
        if not curriculum_entries.exists():
            print("❌ No curriculum found for this batch/semester.")
            return
            
        subjects = [c.subject for c in curriculum_entries]
        print(f"   Found {len(subjects)} subjects in curriculum.")

        # Modify a subject to be a Lab
        # Find a subject with 'LAB' in name, or just pick the last one
        lab_subject = next((s for s in subjects if 'LAB' in s.name.upper()), subjects[-1])
            
        lab_subject.is_lab = True
        lab_subject.lab_duration = 2
        lab_subject.lectures_per_week = 2 
        lab_subject.save()
        print(f"   Configured Subject '{lab_subject.name}' as Lab (Duration: 2 slots)")
        
        # Modify a subject to have high credits/load
        heavy_subject = next((s for s in subjects if s.id != lab_subject.id), subjects[0])
        heavy_subject.lectures_per_week = 4
        heavy_subject.save()
        print(f"   Configured Subject '{heavy_subject.name}' with 4 lectures/week")
        
    except Exception as e:
        print(f"❌ Error setting up data: {e}")
        return

    # 2. Configure Generator with Fixed Breaks
    config = {
        'working_days': ['Mon', 'Tue', 'Wed', 'Thu', 'Fri'],
        'start_time': '09:00',
        'end_time': '16:00',
        'slot_duration': 60,
        'fixed_breaks': [
            {'period': 5, 'label': 'Lunch'}  # Lunch after 4th period (i.e., 5th slot)
        ]
    }
    
    print("\n⚙️  Generating Timetable with Config:")
    print(json.dumps(config, indent=2))
    
    # 3. Run Generation
    try:
        generator = EnhancedTimetableGenerator(
            batch=batch,
            semester=1,
            owner=hod,
            config=config
        )
        
        timetable, conflicts, warnings = generator.generate()
        
        print(f"\n✅ Generation Complete. ID: {timetable.id}")
        print(f"   Conflicts: {len(conflicts)}")
        print(f"   Warnings: {len(warnings)}")
        
        # 4. Verify Constraints
        print("\n🔍 Verifying Constraints:")
        
        cells = timetable.cells.all()
        
        # A. Check Fixed Breaks
        lunch_classes = cells.filter(period=5)
        if lunch_classes.exists():
            print(f"   ❌ FAILED: Found {lunch_classes.count()} classes scheduled during Lunch (Period 5)")
            for c in lunch_classes:
                print(f"      - {c.subject.name} on {c.day}")
        else:
            print("   ✅ PASSED: No classes scheduled during Lunch (Period 5)")
            
        # B. Check Lab Consecutive Slots
        lab_cells = cells.filter(subject=lab_subject).order_by('day', 'period')
        print(f"   Checking Lab '{lab_subject.name}' assignments:")
        
        # Group by day
        lab_days = {}
        for cell in lab_cells:
            if cell.day not in lab_days:
                lab_days[cell.day] = []
            lab_days[cell.day].append(cell.period)
            
        consecutive_found = False
        for day, periods in lab_days.items():
            periods.sort()
            print(f"      - {day}: Periods {periods}")
            # Check for consecutiveness
            for i in range(len(periods) - 1):
                if periods[i+1] == periods[i] + 1:
                    consecutive_found = True
        
        if consecutive_found:
            print("   ✅ PASSED: Found consecutive slots for Lab")
        else:
            print("   ⚠️  WARNING: No consecutive slots found for Lab (might be split across days if load is small)")
            
        # C. Check Subject Load
        heavy_count = cells.filter(subject=heavy_subject).count()
        print(f"   Checking Subject '{heavy_subject.name}' load:")
        print(f"      - Expected: {heavy_subject.lectures_per_week}")
        print(f"      - Actual: {heavy_count}")
        
        if heavy_count == heavy_subject.lectures_per_week:
            print("   ✅ PASSED: Correct number of lectures scheduled")
        else:
            print(f"   ❌ FAILED: Expected {heavy_subject.lectures_per_week}, got {heavy_count}")

    except Exception as e:
        print(f"\n❌ Generation Failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    test_advanced_constraints()
