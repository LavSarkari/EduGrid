import os, sys, django
from django.db.models import Count
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'edugrid_backend.settings')
django.setup()
from students.models import StudentElective

print("Student Elective Counts by Basket:")
counts = StudentElective.objects.values('basket_id').annotate(count=Count('id')).order_by('basket_id')
for c in counts:
    print(f"Basket {c['basket_id']}: {c['count']} students")
    
if not counts:
    print("No student electives found.")
