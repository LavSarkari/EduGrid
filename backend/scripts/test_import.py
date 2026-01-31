import os
import django
import sys

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'edugrid_backend.settings')
django.setup()

print("Attempting to import timetables.views_export...")
try:
    from timetables import views_export
    print("Successfully imported views_export")
    print(f"export_single_timetable: {views_export.export_single_timetable}")
except Exception as e:
    print(f"FAILED to import views_export: {e}")
    import traceback
    traceback.print_exc()
