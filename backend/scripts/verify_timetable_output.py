
import os
import sys
import django

# Setup Django environment
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "edugrid_backend.settings")
django.setup()

from timetables.models import Timetable, TimetableCell

def verify_latest_timetable():
    print("Verifying Latest Timetable Content...")
    
    # Get latest timetable
    timetable = Timetable.objects.last()
    if not timetable:
        print("❌ No timetables found.")
        return

    print(f"Timetable ID: {timetable.id} | Title: {timetable.title} | Status: {timetable.status}")
    
    # Get cells
    cells = TimetableCell.objects.filter(timetable=timetable).select_related('subject', 'faculty', 'room')
    
    print(f"Total Cells: {cells.count()}")
    
    # Check for stacked cells (Same Day/Period)
    schedule = {}
    for cell in cells:
        key = (cell.day, cell.period)
        if key not in schedule:
            schedule[key] = []
        schedule[key].append(cell)
    
    found_parallel = False
    for (day, period), cell_list in schedule.items():
        if len(cell_list) > 1:
            print(f"\n⚡ Stacked Slot Found: {day} P{period} ({len(cell_list)} items)")
            found_parallel = True
            for c in cell_list:
                print(f"   - Subject: {c.subject.name} | Faculty: {c.faculty.user.get_full_name() if c.faculty else 'None'} | Room: {c.room.code if c.room else 'None'} | Elective: {c.is_elective}")
        else:
            # Check if Deep Learning is solo
            c = cell_list[0]
            if "Deep Learning" in c.subject.name or "NLP" in c.subject.name:
                 print(f"\n⚠️  Elective Found SOLO: {day} P{period}")
                 print(f"   - Subject: {c.subject.name} | Elective: {c.is_elective}")

    if not found_parallel:
        print("\n❌ NO Parallel/Stacked slots found in the entire timetable.")
    else:
        print("\n✅ Parallel slots exist in DB.")

if __name__ == '__main__':
    verify_latest_timetable()
