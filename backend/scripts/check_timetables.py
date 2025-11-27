"""
Quick script to check if timetables in database are actually different
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'edugrid_backend.settings')
django.setup()

from timetables.models import Timetable, TimetableCell
from batches.models import Batch

# Get all recent timetables
timetables = Timetable.objects.all().order_by('-created_at')[:5]

print("\n" + "="*80)
print("📊 CHECKING TIMETABLES IN DATABASE")
print("="*80)

for tt in timetables:
    print(f"\n🔹 Timetable ID: {tt.id}")
    print(f"   Batch: {tt.batch.code if tt.batch else 'N/A'}")
    print(f"   Title: {tt.title}")
    print(f"   Status: {tt.status}")
    print(f"   Created: {tt.created_at}")
    
    # Get first 5 cells to compare
    cells = TimetableCell.objects.filter(timetable=tt).order_by('day', 'period')[:5]
    
    print(f"\n   First 5 Cells:")
    for cell in cells:
        print(f"      {cell.day} P{cell.period}: {cell.subject_name} - {cell.faculty_name} - {cell.room_code}")
    
    print(f"\n   Total Cells: {TimetableCell.objects.filter(timetable=tt).count()}")

# Compare two most recent
if len(timetables) >= 2:
    tt1 = timetables[0]
    tt2 = timetables[1]
    
    print("\n" + "="*80)
    print("🔍 COMPARING LAST TWO TIMETABLES")
    print("="*80)
    
    cells1 = list(TimetableCell.objects.filter(timetable=tt1).order_by('day', 'period')[:10])
    cells2 = list(TimetableCell.objects.filter(timetable=tt2).order_by('day', 'period')[:10])
    
    matches = 0
    total = min(len(cells1), len(cells2))
    
    for i in range(total):
        c1, c2 = cells1[i], cells2[i]
        if (c1.day == c2.day and c1.period == c2.period and 
            c1.faculty_id == c2.faculty_id and c1.subject_id == c2.subject_id):
            matches += 1
            print(f"   ❌ MATCH: {c1.day} P{c1.period} - {c1.faculty_name} teaching {c1.subject_name}")
    
    print(f"\n   Matches: {matches}/{total}")
    
    if matches == total:
        print("\n   ⚠️  WARNING: Timetables are IDENTICAL!")
        print("   This means the conflict prevention is NOT working!")
    else:
        print(f"\n   ✅ Timetables are DIFFERENT ({matches} matches out of {total})")
    
print("\n" + "="*80)
