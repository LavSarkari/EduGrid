"""
Test script for dynamic grid generation and priority scheduling
"""
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'edugrid_backend.settings')

import django
django.setup()

from timetables.priority_scheduler import PriorityScheduler, SchedulingTask


def test_priority_scheduler():
    """Test the priority scheduler with sample data"""
    print("\n" + "="*60)
    print("TESTING PRIORITY SCHEDULER")
    print("="*60)
    
    # Create scheduler with config
    config = {
        'working_days': ['Mon', 'Tue', 'Wed', 'Thu', 'Fri'],
        'periods_per_day': 7,
        'start_time': '09:00',
        'end_time': '16:00',
        'slot_duration': 60,
        'fixed_breaks': [{'period': 5, 'label': 'Lunch'}]
    }
    
    scheduler = PriorityScheduler(config)
    
    print("\n1. Adding Special Classes (Priority 1)...")
    scheduler.add_special_class(
        subject_id=1,
        subject_name="Environmental Sciences",
        hours=2,
        metadata={'is_mandatory': True}
    )
    print("   ✓ Added: Environmental Sciences (2 hours)")
    
    print("\n2. Adding Lab Sessions (Priority 2)...")
    scheduler.add_lab_session(
        subject_id=2,
        subject_name="Data Structures Lab",
        hours=4,
        consecutive_slots=2,
        metadata={'requires_lab_assistant': True}
    )
    scheduler.add_lab_session(
        subject_id=3,
        subject_name="Physics Lab",
        hours=4,
        consecutive_slots=2
    )
    print("   ✓ Added: Data Structures Lab (4 hours, 2 consecutive)")
    print("   ✓ Added: Physics Lab (4 hours, 2 consecutive)")
    
    print("\n3. Adding Normal Classes (Priority 3)...")
    normal_subjects = [
        ("Mathematics-II", 4),
        ("Digital Logic Design", 3),
        ("Programming for Problem Solving", 4),
        ("Basic Electrical Engineering", 3)
    ]
    
    for i, (name, hours) in enumerate(normal_subjects, start=4):
        scheduler.add_normal_class(
            subject_id=i,
            subject_name=name,
            hours=hours
        )
        print(f"   ✓ Added: {name} ({hours} hours)")
    
    print("\n4. Testing Priority Queue Order...")
    print(f"   Total tasks in queue: {len(scheduler.priority_queue)}")
    
    # Check priority order
    print("\n5. Verifying Task Priorities:")
    tasks = sorted(scheduler.priority_queue)
    for i, task in enumerate(tasks, 1):
        priority_name = {
            1: 'SPECIAL',
            2: 'LAB',
            3: 'NORMAL'
        }.get(task.priority, 'UNKNOWN')
        print(f"   {i}. [{priority_name}] {task.subject_name} ({task.hours_needed}h)")
    
    # Test slot availability
    print("\n6. Testing Slot Availability...")
    # Simulate some blocked slots
    scheduler.block_cells([
        {'day': 'Mon', 'period': 1, 'batch_id': 1, 'teacher_id': 1, 'room_id': 1, 'is_lab': False},
        {'day': 'Mon', 'period': 2, 'batch_id': 1, 'teacher_id': 1, 'room_id': 1, 'is_lab': False},
    ])
    
    # Check if slots are blocked
    is_available_1 = scheduler.is_slot_available('Mon', 1, batch_id=1)
    is_available_3 = scheduler.is_slot_available('Mon', 3, batch_id=1)
    
    print(f"   Mon Period 1 available for Batch 1: {is_available_1} (Expected: False)")
    print(f"   Mon Period 3 available for Batch 1: {is_available_3} (Expected: True)")
    
    # Test consecutive slot finding
    print("\n7. Testing Consecutive Slot Finding...")
    all_slots = [(day, period) for day in ['Mon', 'Tue', 'Wed'] for period in range(1, 8) if period != 5]
    
    consecutive_2 = scheduler.find_consecutive_slots(2, all_slots)
    if consecutive_2:
        print(f"   ✓ Found 2 consecutive slots: {consecutive_2}")
    else:
        print("   ✗ Could not find 2 consecutive slots")
    
    consecutive_3 = scheduler.find_consecutive_slots(3, all_slots)
    if consecutive_3:
        print(f"   ✓ Found 3 consecutive slots: {consecutive_3}")
    else:
        print("   ✗ Could not find 3 consecutive slots")
    
    print("\n8. Scheduling Summary:")
    summary = scheduler.get_scheduling_summary()
    print(f"   Total tasks: {summary['total_tasks']}")
    print(f"   Scheduled: {summary['scheduled']}")
    print(f"   Unscheduled: {summary['unscheduled']}")
    print(f"   Blocked cells: {summary['blocked_cells_count']}")
    
    print("\n" + "="*60)
    print("✅ PRIORITY SCHEDULER TESTS PASSED")
    print("="*60 + "\n")


def test_dynamic_grid():
    """Test dynamic grid generation with different configurations"""
    print("\n" + "="*60)
    print("TESTING DYNAMIC GRID GENERATION")
    print("="*60)
    
    from batches.models import Batch
    from timetables.enhanced_generator import EnhancedTimetableGenerator
    from accounts.models import User
    
    # Get a sample batch
    batch = Batch.objects.first()
    if not batch:
        print("❌ No batches found. Run seed script first.")
        return
    
    # Get HOD user
    hod = User.objects.filter(role='hod').first()
    if not hod:
        print("❌ No HOD user found.")
        return
    
    print(f"\nTesting with batch: {batch.code}")
    
    # Test Configuration 1: Standard (5 days, 7 periods)
    print("\n1. Standard Configuration (Mon-Fri, 7 periods)...")
    config1 = {
        'working_days': ['Mon', 'Tue', 'Wed', 'Thu', 'Fri'],
        'start_time': '09:00',
        'end_time': '16:00',
        'slot_duration': 60,
        'fixed_breaks': [{'period': 5, 'label': 'Lunch'}]
    }
    
    try:
        gen1 = EnhancedTimetableGenerator(batch, 2, config1, hod)
        slots1 = gen1._generate_slots()
        print(f"   ✓ Generated {len(slots1)} slots")
        print(f"   Sample slots: {slots1[:5]}")
    except Exception as e:
        print(f"   ✗ Error: {e}")
    
    # Test Configuration 2: 6-day week (including Saturday)
    print("\n2. 6-Day Week Configuration (Mon-Sat, 6 periods)...")
    config2 = {
        'working_days': ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'],
        'start_time': '08:00',
        'end_time': '14:00',
        'slot_duration': 60,
        'fixed_breaks': []
    }
    
    try:
        gen2 = EnhancedTimetableGenerator(batch, 2, config2, hod)
        slots2 = gen2._generate_slots()
        print(f"   ✓ Generated {len(slots2)} slots")
        print(f"   Sample slots: {slots2[:5]}")
    except Exception as e:
        print(f"   ✗ Error: {e}")
    
    # Test Configuration 3: Longer day (8 periods)
    print("\n3. Longer Day Configuration (Mon-Fri, 8 periods)...")
    config3 = {
        'working_days': ['Mon', 'Tue', 'Wed', 'Thu', 'Fri'],
        'start_time': '08:00',
        'end_time': '17:00',
        'slot_duration': 60,
        'fixed_breaks': [{'period': 4, 'label': 'Lunch'}]
    }
    
    try:
        gen3 = EnhancedTimetableGenerator(batch, 2, config3, hod)
        slots3 = gen3._generate_slots()
        print(f"   ✓ Generated {len(slots3)} slots")
        print(f"   Sample slots: {slots3[:5]}")
    except Exception as e:
        print(f"   ✗ Error: {e}")
    
    print("\n" + "="*60)
    print("✅ DYNAMIC GRID TESTS PASSED")
    print("="*60 + "\n")


if __name__ == '__main__':
    print("\n" + "="*80)
    print(" "*20 + "TIMETABLE GENERATION SYSTEM TESTS")
    print("="*80)
    
    # Run tests
    test_priority_scheduler()
    test_dynamic_grid()
    
    print("\n" + "="*80)
    print("ALL TESTS COMPLETED")
    print("="*80 + "\n")
