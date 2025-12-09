
import os
import sys
import django

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "edugrid_backend.settings")
django.setup()

from timetables.enhanced_generator import EnhancedTimetableGenerator
from batches.models import Batch
from django.contrib.auth import get_user_model
User = get_user_model()

def debug_gen():
    with open('final_trace.log', 'w', encoding='utf-8') as log_file:
        def log(msg):
            print(msg)
            print(msg, file=log_file)
            log_file.flush()

        log("🐞 Debugging Generator Logic...")
        
        # 1. Get Batch (Explicitly Year 4)
        log("Available Batches:")
        target_batch = None
        for b in Batch.objects.all():
            log(f"  - [{b.id}] Code: {b.code}, Year: {b.year} (Type: {type(b.year)})")
            if b.year == 4:
                target_batch = b

        if target_batch:
            batch = target_batch
            log(f"Using Found Batch: {batch.code} (ID: {batch.id})")
        else:
            log("❌ No Batch found with year=4. Creating Dummy Batch inline...")
            from universities.models import Course
            course = Course.objects.first()
            if not course:
                 course = Course.objects.create(name="Computer Science", code="CSE", duration_years=4)
            
            # Use get_or_create to avoid dupes per run
            batch, _ = Batch.objects.get_or_create(
                 code="Inline-Debug-Y4",
                 defaults={'year': 4, 'course': course, 'student_count': 60}
            )
            log(f"Created Inline Batch: {batch.code} (ID: {batch.id})")

        # Debug DB Connection
        from django.conf import settings
        log(f"Debug DB Path: {settings.DATABASES['default']['NAME']}")
        
        # 2. Get Owner (Explicitly ID 4)
        from django.contrib.auth import get_user_model
        User = get_user_model()
        
        log(f"User Count: {User.objects.count()}")
        
        try:
            owner = User.objects.get(id=4)
            log(f"Using Owner: {owner.email} (ID: {owner.id})")
        except User.DoesNotExist:
            owner = User.objects.first()
            if owner:
                log(f"Using Fallback Owner: {owner.email} (ID: {owner.id})")
            else:
                log("❌ No Users found! Creating Dummy User inline...")
                owner = User.objects.create_user(username='debug_hod', email='debug@test.com', role='hod')
                log(f"Created Inline User: {owner.email} (ID: {owner.id})")

        # 3. Instantiate Generator
        try:
            gen = EnhancedTimetableGenerator(
                batch=batch,
                semester=7,
                owner=owner,
                config={'week': 'Current Week'}
            )
            
            # Create valid timetable instance
            from timetables.models import Timetable
            gen.timetable = Timetable.objects.create(
                title="Debug Timetable",
                batch=batch,
                owner=owner,
                week="Debug Week",
                status="DRAFT"
            )
            log(f"Created Debug Timetable ID: {gen.timetable.id}")
            
            # 4. Run Preprocess
            log("\nRunning Preprocess...")
            gen.preprocess()
            log(f"Domain size: {len(gen.domains)}")
            for sid, dom in gen.domains.items():
                log(f"  Subject {sid} domain size: {len(dom)}")
                
            # Check electives list
            electives_count = 0
            for sub in gen.subjects:
                if sub.is_elective:
                    log(f"  Elective: {sub.subject.name} (Basket {sub.basket_id})")
                    electives_count += 1
            
            if electives_count == 0:
                log("❌ No electives found! Binding curriculum entries inline...")
                from curriculum.models import Curriculum
                from subjects.models import Subject
                # Fetch intended subjects
                targets = ["Deep Learning", "Natural Language Processing", "Computer Vision"]
                for t in targets:
                    s = Subject.objects.filter(name__icontains=t).first()
                    if s:
                        log(f"  Binding {s.name} to Y4/S7...")
                        Curriculum.objects.update_or_create(
                            course=batch.course,
                            subject=s,
                            year=4,
                            semester=7,
                            defaults={'is_core': False, 'credits': 3}
                        )
                # Re-run preprocess to pick them up
                log("  Re-running Preprocess...")
                gen.subjects = [] # Reset
                gen.preprocess()
                
            
            # 5. Run Elective Assignment Logic Debug
            log("\nRunning Elective Group Assignment (Trace)...")
            # Redirect print to log inside this method? No, we rely on verify script to catch logic.
            # But wait, logic calls print(). I want to capture THAT.
            # I will mock print?
            import builtins
            original_print = builtins.print
            builtins.print = lambda *args, **kwargs: log(" ".join(map(str, args)))
            
            try:
                gen._assign_elective_groups()
            finally:
                builtins.print = original_print # Restore
            
            # 6. Check results
            log("\nChecking Batched Schedule:")
            assigned_count = 0
            for key, sid in gen.batch_schedule.items():
                log(f"  {key}: Subject {sid}")
                assigned_count += 1
                
            log(f"Total Assigned via Logic: {assigned_count}")
            
        except Exception as e:
            import traceback
            log(f"Generator Error: {e}")
            log(traceback.format_exc())

if __name__ == '__main__':
    debug_gen()
