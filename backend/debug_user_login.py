
import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'edugrid_backend.settings')
django.setup()

from accounts.models import User
from universities.models import Department, University

def check_user(username_or_email):
    print(f"--- Checking {username_or_email} ---")
    user = User.objects.filter(username__iexact=username_or_email).first()
    if not user:
        user = User.objects.filter(email__iexact=username_or_email).first()
    
    if not user:
        print("User not found.")
        return

    print(f"Username: {user.username}")
    print(f"Email: {user.email}")
    print(f"Role: {user.role}")
    print(f"Is Active: {user.is_active}")
    print(f"University: {user.university}")
    print(f"Course: {user.course}")
    
    if user.role == 'hod':
        try:
            dept = Department.objects.get(hod=user)
            print(f"Managed Dept: {dept.name} (Uni: {dept.university})")
            
            if dept.university != user.university:
                print("❌ ERROR: Dept University mismatch!")
            if user.course and dept.course != user.course:
                print(f"❌ ERROR: Dept Course mismatch! (Dept Course: {dept.course})")
                
        except Department.DoesNotExist:
            print("❌ ERROR: No Department assigned to HOD!")
    
    print("--------------------------------")

print("Checking 'Lav'...")
check_user('Lav')

print("Checking HODs...")
hods = User.objects.filter(role='hod')[:5]
for h in hods:
    check_user(h.username)
