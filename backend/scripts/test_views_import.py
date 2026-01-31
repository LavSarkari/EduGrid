import os
import django
import sys

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'edugrid_backend.settings')
django.setup()

print("Testing views_export.py import...")
try:
    from timetables import views_export
    print("✓ Module imported successfully")
    print(f"✓ export_single_timetable: {views_export.export_single_timetable}")
    print(f"✓ SERVICE_AVAILABLE: {views_export.SERVICE_AVAILABLE}")
except Exception as e:
    print(f"✗ FAILED to import: {e}")
    import traceback
    traceback.print_exc()
