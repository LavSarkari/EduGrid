"""
Quick script to create a teacher user for testing
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'edugrid_backend.settings')
django.setup()

from accounts.models import User
from faculty.models import Faculty
from universities.models import Department

# Create or get teacher user
email = 'teacher@edugrid.com'
password = 'teacher123'

try:
    teacher = User.objects.get(email=email)
    print(f"✅ Teacher already exists: {email}")
except User.DoesNotExist:
    teacher = User.objects.create_user(
        username='teacher',
        email=email,
        password=password,
        role='teacher',
        first_name='Dr. Rajesh',
        last_name='Kumar'
    )
    print(f"✅ Created teacher user: {email}")
    print(f"   Password: {password}")

# Create Faculty record if doesn't exist
try:
    faculty = Faculty.objects.get(user=teacher)
    print(f"✅ Faculty record exists: {faculty.name}")
except Faculty.DoesNotExist:
    department = Department.objects.first()
    if department:
        faculty = Faculty.objects.create(
            user=teacher,
            name=f"{teacher.first_name} {teacher.last_name}",
            email=teacher.email,
            department=department
        )
        print(f"✅ Created faculty record: {faculty.name}")
        print(f"   Department: {department.name}")
    else:
        print("❌ No department found. Please create one first.")

print(f"\n📋 Login Credentials:")
print(f"   Email: {email}")
print(f"   Password: {password}")
print(f"   Role: teacher")
print(f"\n🌐 Login at: http://localhost:3000/login")
