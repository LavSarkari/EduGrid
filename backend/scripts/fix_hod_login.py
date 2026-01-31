
import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'edugrid_backend.settings')
django.setup()

from accounts.models import User
from universities.models import Department

def fix_hods():
    print("Fixing HOD users...")
    hods = User.objects.filter(role='hod')
    count = 0
    for user in hods:
        try:
            dept = Department.objects.get(hod=user)
            updated = False
            
            if user.university != dept.university:
                print(f"Updating University for {user.username}: {user.university} -> {dept.university}")
                user.university = dept.university
                updated = True
                
            if dept.course and user.course != dept.course:
                print(f"Updating Course for {user.username}: {user.course} -> {dept.course}")
                user.course = dept.course
                updated = True
                
            if updated:
                user.save()
                count += 1
                
        except Department.DoesNotExist:
            print(f"Skipping {user.username}: No department assigned.")
            
    print(f"Fixed {count} HOD users.")

if __name__ == "__main__":
    fix_hods()
