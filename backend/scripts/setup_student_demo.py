import os, sys, django

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'edugrid_backend.settings')
django.setup()

from django.contrib.auth import get_user_model
from students.models import Student
from subjects.models import Subject
from batches.models import Batch
from universities.models import University, Department
from scripts.seed_complete import seed_all_data

User = get_user_model()

def setup_demo():
    print("🚀 STARTING DEMO SETUP...")
    
    # 1. Run Base Seed
    data = seed_all_data()
    uni = data['university']
    dept_cse = Department.objects.get(code="CSE")
    
    # 2. Create Student User
    # Uni Code: SMSL (from seed)
    # Dept Code: CSE
    # Roll: 001
    
    username = "SMSL-CSE-001"
    print(f"\n👤 Creating Student User: {username}")
    
    if User.objects.filter(username=username).exists():
        print("   User already exists, resetting...")
        User.objects.filter(username=username).delete()
        
    student_user = User.objects.create_user(
        username=username,
        email="student001@smslucknow.ac.in",
        password="Student@123",
        role="student",
        first_name="Rahul",
        last_name="Sharma",
        university=uni
    )
    print("   ✅ User Created")
    
    # 3. Create Student Profile
    print(f"👤 Creating Student Profile linked to {username}...")
    # Find a batch
    batch_cse_a = Batch.objects.filter(code="CSE-A").first()
    
    Student.objects.create(
        student_id="001", # Roll Number
        name="Rahul Sharma",
        email="student001@smslucknow.ac.in",
        university=uni,
        batch=batch_cse_a
    )
    print("   ✅ Student Profile Created")
    
    # 4. Patch Subjects for Frontend Mock Compatibility
    # Frontend Mock uses Basket 101 with Subject IDs 5, 6, 7
    print("\n🔧 Patching Subjects for Frontend Mock Compatibility...")
    
    # We need to ensure Subject ID 5, 6, 7 exist and have basket_id=101
    # Check if we have enough subjects
    all_subjects = list(Subject.objects.all().order_by('id'))
    if len(all_subjects) < 12:
        print("   ⚠️ Not enough subjects to patch ID 5,6,7. Creating dummies.")
        # Create dummies if needed (unlikely with seed_complete)
        
    targets = [5, 6, 7]
    for tid in targets:
        try:
            sub = Subject.objects.get(id=tid)
            sub.basket_id = 101
            sub.is_elective = True
            sub.max_capacity = 60 # Ensure seats
            sub.save()
            print(f"   ✅ Patched Subject {sub.id} ({sub.name}) -> Basket 101")
        except Subject.DoesNotExist:
            print(f"   ⚠️ Subject {tid} not found, creating it...")
            Subject.objects.create(
                id=tid, 
                name=f"Mock Subject {tid}", 
                code=f"MOCK-{tid}", 
                university=uni, 
                basket_id=101, 
                is_elective=True,
                credits=3
            )

    print("\n" + "="*50)
    print("🎉 DEMO SETUP COMPLETE")
    print("="*50)
    print("👉 Login Details for Student Portal:")
    print("   Role: Student")
    print(f"   Uni Code:  {uni.code}")
    print(f"   Dept Code: {dept_cse.code}")
    print("   Roll No:   001")
    print("   Password:  Student@123")
    print("="*50)

if __name__ == '__main__':
    setup_demo()
