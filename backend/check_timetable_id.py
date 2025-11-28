import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'edugrid_backend.settings')
django.setup()

from timetables.models import Timetable

try:
    t = Timetable.objects.get(id=289)
    print(f"Timetable 289 found: {t}")
    print(f"Status: {t.status}")
    print(f"Batch: {t.batch}")
except Timetable.DoesNotExist:
    print("Timetable 289 does NOT exist in the database.")
except Exception as e:
    print(f"Error checking timetable: {e}")
