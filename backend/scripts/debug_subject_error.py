import os, sys, django
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'edugrid_backend.settings')
django.setup()
from subjects.models import Subject
from universities.models import Department

dept = Department.objects.get(code='CSE')
uni = dept.university
print(f"Dept: {dept}, Uni: {uni} (ID: {uni.id})")

name = "Cloud Computing"
code = "CSE-E10-CL"

print(f"Checking Name='{name}', Uni={uni.id}")
s1 = Subject.objects.filter(name=name, university=uni).first()
print(f"Result by Name: {s1}")

print(f"Checking Code='{code}', Uni={uni.id}")
s2 = Subject.objects.filter(code=code, university=uni).first()
print(f"Result by Code: {s2}")

if not s1 and not s2:
    print("Subject NOT found by standard filters.")
    # Try case insensitive
    s3 = Subject.objects.filter(name__iexact=name, university=uni).first()
    print(f"Result by Name (iexact): {s3}")
    
    # Try excluding uni
    s4 = Subject.objects.filter(name=name).first()
    print(f"Result by Name (Any Uni): {s4} (Uni: {s4.university.id if s4 and s4.university else 'None'})")
