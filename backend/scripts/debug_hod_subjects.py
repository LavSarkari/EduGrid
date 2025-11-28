import os, sys, django
from django.db.models import Q

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'edugrid_backend.settings')
django.setup()

from django.contrib.auth import get_user_model
from universities.models import Department
from subjects.models import Subject

User = get_user_model()

def debug_hod_subjects(email):
    print(f"Debugging for user: {email}")
    try:
        user = User.objects.get(email=email)
        print(f"User found: {user.username}, Role: {user.role}")
    except User.DoesNotExist:
        print("User not found")
        return

    if user.role != 'hod':
        print("User is not HOD")
        return

    try:
        department = Department.objects.get(hod=user)
        print(f"Department: {department.name}, Course: {department.course}")
    except Department.DoesNotExist:
        print("Department not found for HOD")
        return

    if department.course:
        print(f"Filtering subjects for Course: {department.course.name}")
        queryset = Subject.objects.filter(
            Q(curriculum_entries__course=department.course) |
            Q(elective_options__elective_group__course=department.course)
        ).distinct()
        
        print(f"Found {queryset.count()} subjects:")
        for s in queryset:
            print(f" - {s.code}: {s.name}")
            
        # Check for a specific BCA subject to see why it might be included (or if it is excluded here)
        bca_subject = Subject.objects.filter(code='BCA101').first()
        if bca_subject:
            print(f"\nChecking BCA101 ({bca_subject.name}):")
            is_in_query = queryset.filter(id=bca_subject.id).exists()
            print(f" - Is in filtered queryset? {is_in_query}")
            
            # Check its curriculum entries
            print(" - Curriculum Entries:")
            for ce in bca_subject.curriculum_entries.all():
                print(f"   - Course: {ce.course.name}")
    else:
        print("Department has no course assigned")

if __name__ == "__main__":
    debug_hod_subjects('hod.cse@smslucknow.ac.in')
