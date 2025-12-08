import os
import sys
import django
import json

# Setup Django
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "edugrid_backend.settings")
django.setup()

from timetables.models import Timetable
from timetables.serializers import TimetableSerializer

def check_timetables():
    print("Checking latest timetables...")
    timetables = Timetable.objects.filter(title__icontains="CSE-2025-Demo").order_by('-created_at')[:3]
    
    if not timetables:
        print("No timetables found.")
        return

    for t in timetables:
        print(f"\n--- Timetable ID: {t.id} ({t.title}) ---")
        serializer = TimetableSerializer(t)
        data = serializer.data
        
        cells = data.get('cells', [])
        print(f"Total Cells: {len(cells)}")
        
        # Group by slot
        slots = {}
        for c in cells:
            key = (c['day'], c['period'])
            if key not in slots:
                slots[key] = []
            slots[key].append(c)
            
        # Check for multi-cell slots
        multi_slots = {k: v for k, v in slots.items() if len(v) > 1}
        
        if multi_slots:
            print(f"Found {len(multi_slots)} slots with multiple assignments:")
            for (day, period), assignments in multi_slots.items():
                print(f"  Slot {day} P{period}: {len(assignments)} items")
                for a in assignments:
                    print(f"    - {a.get('subject_name')} ({a.get('room_code')}) [ID: {a.get('id')}]")
        else:
            print("No slots with multiple assignments found.")

if __name__ == "__main__":
    check_timetables()
