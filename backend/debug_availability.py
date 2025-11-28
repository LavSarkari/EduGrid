import os
import django
import sys

# Add current directory to path
sys.path.append(os.getcwd())

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'edugrid_backend.settings')
django.setup()

from timetables.models import Timetable
from timetables.services.availability_checker import AvailabilityChecker

try:
    timetable_id = 293
    timetable = Timetable.objects.get(id=timetable_id)
    print(f"Testing with Timetable: {timetable.id}, Batch: {timetable.batch_id}")

    checker = AvailabilityChecker(timetable_id=timetable_id)
    
    print("Calling get_available_teachers...")
    result = checker.get_available_teachers(
        day='Mon',
        period=1,
        batch_id=timetable.batch_id
    )
    
    print("Success!")
    print(f"Available: {len(result['available'])}")
    print(f"Busy: {len(result['busy'])}")

except Exception as e:
    print(f"Error occurred: {e}")
    import traceback
    traceback.print_exc()
