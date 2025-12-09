
import os
import sys
import django

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "edugrid_backend.settings")
django.setup()

from subjects.models import Subject
from faculty.models import FacultySubject, Faculty

def check_mappings():
    print("Checking Faculty Mappings for Electives...")
    
    electives = ['Deep Learning', 'Natural Language Processing', 'Computer Vision']
    
    for name in electives:
        try:
            sub = Subject.objects.get(name__iexact=name)
            mappings = FacultySubject.objects.filter(subject=sub)
            if mappings.exists():
                print(f"✅ {name}: Assigned to {mappings.count()} faculty.")
                for m in mappings:
                     print(f"   - {m.faculty.user.get_full_name()}")
            else:
                print(f"❌ {name}: NO FACULTY ASSIGNED!")
                
                # Attempt to auto-assign for debugging
                # Find 'Dr. Elective 1' or any faculty
                # Just pick the first faculty found
                first_fac = Faculty.objects.first()
                if first_fac:
                    FacultySubject.objects.create(faculty=first_fac, subject=sub)
                    print(f"   🛠️  Auto-assigned to {first_fac.user.get_full_name()} (FIXED)")
                else:
                    print("   ❌ No faculty exist in DB to assign.")

        except Subject.DoesNotExist:
            print(f"❌ Subject {name} not found in DB.")

if __name__ == '__main__':
    check_mappings()
