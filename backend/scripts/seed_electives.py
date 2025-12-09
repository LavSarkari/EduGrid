import os
import sys
import random
import django
from django.db import IntegrityError

# Setup Django
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'edugrid_backend.settings')
django.setup()

from subjects.models import Subject
from universities.models import Department, University
from curriculum.models import Curriculum
from students.models import Student, StudentElective
from batches.models import Batch
from faculty.models import Faculty, FacultySubject

def seed_electives():
    print("🌱 Seeding Elective Data (Additive)...")
    
    # 1. Get Context
    try:
        dept = Department.objects.get(code='CSE')
    except Department.DoesNotExist:
        print("❌ CSE Department not found. Run seed_large_scale.py first.")
        return

    uni = dept.university
    
    # Target Year 2 (Sem 3)
    YEAR = 2
    SEMESTER_ABS = 3
    # Normalized semester for curriculum is usually 1 (Odd)
    SEMESTER_REL = 1 
    
    
    # ==========================================
    # PART 1: CSE Electives (Basket 10)
    # ==========================================
    print(f"   Targeting {dept.name} - Year {YEAR}, Sem {SEMESTER_ABS}")
    
    BASKET_ID = 10
    ELECTIVE_NAMES = ["Cloud Computing", "Data Mining", "Network Security"]
    
    electives_10 = _create_electives(uni, dept, YEAR, SEMESTER_REL, BASKET_ID, ELECTIVE_NAMES)
    _assign_students(dept, YEAR, BASKET_ID, electives_10)

    # ==========================================
    # PART 2: ECE Electives (Basket 20)
    # ==========================================
    try:
        dept_ece = Department.objects.get(code='ECE')
        print(f"\n   Targeting {dept_ece.name} - Year {YEAR}, Sem {SEMESTER_ABS}")
        
        BASKET_ID_20 = 20
        ECE_ELECTIVES = ["VLSI Design", "Embedded Systems", "Robotics"]
        
        electives_20 = _create_electives(uni, dept_ece, YEAR, SEMESTER_REL, BASKET_ID_20, ECE_ELECTIVES)
        _assign_students(dept_ece, YEAR, BASKET_ID_20, electives_20)
        
    except Department.DoesNotExist:
        print("⚠️ ECE Department not found. Skipping Basket 20.")

    # ==========================================
    # PART 3: Open Electives (Basket 99) - CROSS DEPT
    # ==========================================
    print(f"\n   Targeting OPEN ELECTIVES (Basket 99) - Year {YEAR}")
    
    BASKET_ID_99 = 99
    
    OPEN_ELECTIVES = ["Intro to Psychology", "Spanish Language", "Digital Photography", "Financial Literacy"]
    
    electives_99 = []
    for name in OPEN_ELECTIVES:
        code = f"OPEN-{BASKET_ID_99}-{name[:3].upper()}"
        
        # Open Electives might not belong to strict department logic in helper, so handle here manually or use helper if adaptable
        # Using helper with dept=None might break code generation if helper assumes dept.code
        # Lets use manual logic for Open Electives similar to robust helper
        
        sub = Subject.objects.filter(code=code, university=uni).first()
        if not sub:
            sub = Subject.objects.filter(name=name, university=uni).first()
            
        if not sub:
            try:
                sub = Subject.objects.create(
                    name=name, code=code, university=uni, department=None,
                    credits=3, lectures_per_week=3,
                    is_elective=True, basket_id=BASKET_ID_99, max_capacity=100
                )
                print(f"   ✅ Created Open Elective: {name}")
            except IntegrityError:
                 print(f"   ⚠️ IntegrityError for {name}. Fetching existing...")
                 sub = Subject.objects.filter(name=name, university=uni).first()
                 
        else:
             print(f"   ℹ️  Open Elective exists: {name}")
             if not sub.is_elective: sub.is_elective=True; sub.save()

        if sub:
            electives_99.append(sub)

            # Add to Curriculum for MULTIPLE departments (CSE, ME, ECE)
            for d_code in ['CSE', 'ME', 'ECE']:
                try:
                    d = Department.objects.get(code=d_code)
                    Curriculum.objects.get_or_create(
                        course=d.course, subject=sub, year=YEAR, semester=SEMESTER_REL,
                        defaults={'is_core': False, 'credits': 3}
                    )
                except: pass

    # Assign Students from CSE and ME to these Open Electives
    print("   Distributing Open Electives to CSE and ME students...")
    _assign_students_cross_dept(['CSE', 'ME'], YEAR, BASKET_ID_99, electives_99)


def _create_electives(uni, dept, year, sem_rel, basket_id, names):
    created_list = []
    for name in names:
        code = f"{dept.code}-E{basket_id}-{name[:2].upper()}"
        
        # Robust Lookup: Try Code first, then Name
        sub = Subject.objects.filter(code=code, university=uni).first()
        if not sub:
            sub = Subject.objects.filter(name=name, university=uni).first()
            
        if not sub:
            # Create new
            try:
                sub = Subject.objects.create(
                    name=name, code=code, university=uni, department=dept,
                    credits=3, lectures_per_week=3,
                    is_elective=True, basket_id=basket_id, max_capacity=60
                )
                print(f"   ✅ Created Elective: {name}")
            except IntegrityError as e:
                print(f"   ⚠️ IntegrityError for {name}: {e}. Fetching existing...")
                sub = Subject.objects.filter(name=name, university=uni).first()
                if not sub:
                    sub = Subject.objects.filter(code=code, university=uni).first()
            except Exception as e:
                print(f"   ❌ ERROR creating {name}: {e}")
                continue
        else:
            print(f"   ℹ️  Elective exists: {name} (Checking updates...)")
            # Update fields if needed
            changed = False
            if not sub.is_elective: sub.is_elective = True; changed = True
            if sub.basket_id != basket_id: sub.basket_id = basket_id; changed = True
            if not sub.code and code: sub.code = code; changed = True
            if changed: sub.save()
            
        if sub:
            created_list.append(sub)
            
            # Curriculum
            if dept and dept.course:
                Curriculum.objects.get_or_create(
                    course=dept.course, subject=sub, year=year, semester=sem_rel,
                    defaults={'is_core': False, 'credits': 3}
                )
            
            # Map Faculty
            if dept:
                facs = Faculty.objects.filter(department=dept)
                if facs.exists():
                    FacultySubject.objects.get_or_create(faculty=random.choice(facs), subject=sub)
                
    return created_list

def _assign_students(dept, year, basket_id, electives):
    if not electives: return
    batches = Batch.objects.filter(department=dept, year=year)
    count = 0
    for batch in batches:
        students = Student.objects.filter(batch=batch)
        for student in students:
            if StudentElective.objects.filter(student=student, basket_id=basket_id).exists(): continue
            
            choice = random.choice(electives)
            StudentElective.objects.create(student=student, subject=choice, basket_id=basket_id)
            count += 1
    print(f"   Assigned {count} students from {dept.code} to Basket {basket_id}")

def _assign_students_cross_dept(dept_codes, year, basket_id, electives):
    if not electives: return
    count = 0
    for d_code in dept_codes:
        try:
            dept = Department.objects.get(code=d_code)
            batches = Batch.objects.filter(department=dept, year=year)
            for batch in batches:
                students = Student.objects.filter(batch=batch)
                # Enroll 30% of students in Open Elective (others might have free slot)
                for student in students:
                    if random.random() > 0.3: continue 
                    
                    if StudentElective.objects.filter(student=student, basket_id=basket_id).exists(): continue
                    
                    choice = random.choice(electives)
                    StudentElective.objects.create(student=student, subject=choice, basket_id=basket_id)
                    count += 1
        except: pass
    print(f"   Assigned {count} students (Cross-Dept) to Basket {basket_id}")


if __name__ == '__main__':
    seed_electives()
