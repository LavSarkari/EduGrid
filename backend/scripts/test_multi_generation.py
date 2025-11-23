"""
Test script for multi-alternative timetable generation
Run this to test the new implementation with sample data
"""
import os
import django
import sys

# Setup Django
sys.path.append(r'c:\Users\LavSarkari\Desktop\edugrid\backend')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'edugrid_backend.settings')
django.setup()

from django.contrib.auth import get_user_model
from batches.models import Batch
from subjects.models import Subject
from faculty.models import Faculty, FacultySubject
from rooms.models import Room
from universities.models import University, Department, Course

# Import after Django setup
from timetables import multi_generator
from timetables.multi_generator import MultiTimetableGenerator

User = get_user_model()

def setup_test_data():
    """Setup realistic test data for timetable generation"""
    
    print("\n🔧 Setting up test data...")
    
    # Get or create university
    university, _ = University.objects.get_or_create(
        name="Test University",
        defaults={'code': 'TU', 'address': 'Test City'}
    )
    
    # Get or create course
    course, _ = Course.objects.get_or_create(
        name="Computer Science",
        university=university,
        defaults={
            'code': 'CS',
            'duration_years': 4
        }
    )
    
    # Get or create department
    department, _ = Department.objects.get_or_create(
        name="Computer Science",
        university=university,
        defaults={'code': 'CS', 'course': course}
    )
    
    # Get or create HOD user
    hod_user, _ = User.objects.get_or_create(
        username='test_hod',
        defaults={
            'email': 'test_hod@test.edu',
            'role': 'hod',
            'onboarding_completed': True,
            'university': university
        }
    )
    
    # Update department's HOD
    department.hod = hod_user
    department.save()
    
    # Create batch
    batch, _ = Batch.objects.get_or_create(
        code='Y2-A',
        department=department,
        defaults={
            'program': 'B.Tech',
            'year': 2,
            'section': 'A',
            'student_count': 60,
            'course': course
        }
    )
    
    # Create subjects
    subjects_data = [
        {'name': 'Data Structures', 'code': 'CS201', 'credits': 4},
        {'name': 'Database Systems', 'code': 'CS202', 'credits': 4},
        {'name': 'Operating Systems', 'code': 'CS203', 'credits': 3},
        {'name': 'Computer Networks', 'code': 'CS204', 'credits': 3},
        {'name': 'Software Engineering', 'code': 'CS205', 'credits': 3},
    ]
    
    subjects = []
    for subj_data in subjects_data:
        subject, _ = Subject.objects.get_or_create(
            code=subj_data['code'],
            university=university,
            defaults={'name': subj_data['name']}
        )
        subjects.append(subject)
        
        # Add to curriculum
        from curriculum.models import Curriculum
        Curriculum.objects.get_or_create(
            course=course,
            year=2,
            semester=1,
            subject=subject,
            defaults={
                'is_core': True,
                'credits': subj_data['credits']
            }
        )
    
    # Create faculty
    faculty_data = [
        {'name': 'Dr. Smith', 'id': 'FAC001', 'subject': subjects[0]},
        {'name': 'Dr. Johnson', 'id': 'FAC002', 'subject': subjects[1]},
        {'name': 'Dr. Williams', 'id': 'FAC003', 'subject': subjects[2]},
        {'name': 'Dr. Brown', 'id': 'FAC004', 'subject': subjects[3]},
        {'name': 'Dr. Davis', 'id': 'FAC005', 'subject': subjects[4]},
    ]
    
    faculty_list = []
    for fac_data in faculty_data:
        faculty, _ = Faculty.objects.get_or_create(
            faculty_id=fac_data['id'],
            department=department,
            defaults={
                'name': fac_data['name'],
                'email': f"{fac_data['id'].lower()}@test.edu",
                'rank': 'Professor'
            }
        )
        faculty_list.append(faculty)
        
        # Map faculty to subject
        FacultySubject.objects.get_or_create(
            faculty=faculty,
            subject=fac_data['subject'],
            defaults={'is_primary': True}
        )
    
    # Create rooms
    rooms_data = [
        {'code': 'CR-101', 'capacity': 70, 'type': 'Lecture'},
        {'code': 'CR-102', 'capacity': 70, 'type': 'Lecture'},
        {'code': 'CR-103', 'capacity': 70, 'type': 'Lecture'},
        {'code': 'LAB-1', 'capacity': 40, 'type': 'Lab'},
        {'code': 'LAB-2', 'capacity': 40, 'type': 'Lab'},
    ]
    
    for room_data in rooms_data:
        Room.objects.get_or_create(
            code=room_data['code'],
            university=university,
            defaults={
                'capacity': room_data['capacity'],
                'room_type': room_data['type'],
                'department': department
            }
        )
    
    print("✅ Test data setup complete!")
    print(f"   University: {university.name}")
    print(f"   Department: {department.name}")
    print(f"   Batch: {batch.code}")
    print(f"   Subjects: {len(subjects)}")
    print(f"   Faculty: {len(faculty_list)}")
    print(f"   Rooms: {len(rooms_data)}")
    
    return batch, hod_user


def test_multi_generation():
    """Test multi-alternative timetable generation"""
    
    # Setup test data
    batch, hod_user = setup_test_data()
    
    print("\n\n" + "="*60)
    print("🚀 TESTING MULTI-ALTERNATIVE TIMETABLE GENERATION")
    print("="*60)
    
    # Configuration
    config = {
        'break_periods': [3],  # Period 3 is break
        'max_iterations': 1000,
    }
    
    # Special classes (priority filling)
    special_classes = [
        {
            'subject_id': Subject.objects.get(code='CS201').id,
            'faculty_id': Faculty.objects.get(faculty_id='FAC001').id,
            'room_id': Room.objects.get(code='CR-101').id,
            'day': 'Mon',
            'period': 1,
        },
    ]
    
    # Create generator
    generator = MultiTimetableGenerator(
        batch=batch,
        semester=1,
        owner=hod_user,
        special_classes=special_classes,
        config=config
    )
    
    # Generate 4 alternatives
    print("\n📊 Generating 4 alternative timetables...")
    alternatives = generator.generate_alternatives(num_alternatives=4)
    
    print(f"\n✅ Successfully generated {len(alternatives)} alternatives\n")
    
    # Display results
    print("\n" + "="*60)
    print("📈 COMPARISON OF ALTERNATIVES")
    print("="*60 + "\n")
    
    for timetable, analytics in alternatives:
        print(f"📋 Alternative {analytics.alternative_number}: {timetable.title}")
        print(f"   Quality Score: {analytics.quality_score:.1f}/100")
        print(f"   Conflicts: {analytics.conflict_count}")
        print(f"   Classes: {analytics.total_classes}")
        print(f"   Workload Balance (σ): {analytics.faculty_workload_balance:.2f}")
        print(f"   Constraint Satisfaction: {analytics.constraint_satisfaction_rate:.1f}%")
        print(f"   Room Utilization: {analytics.room_utilization_percentage:.1f}%")
        print(f"   Avg Gaps/Day: {analytics.avg_gaps_per_day:.1f}")
        print(f"   Faculty Hours: Min={analytics.min_faculty_hours}, "
              f"Avg={analytics.avg_faculty_hours:.1f}, Max={analytics.max_faculty_hours}")
        print()
    
    # Get comparison data
    comparison = generator.get_comparison_data()
    
    print("\n" + "="*60)
    print("🏆 RECOMMENDATIONS")
    print("="*60 + "\n")
    
    for rec in comparison['recommendations']:
        print(f"⭐ {rec['type'].upper()}: Alternative {rec['alternative']}")
        print(f"   Reason: {rec['reason']}")
        print()
    
    print("\n" + "="*60)
    print("📊 METRICS COMPARISON")
    print("="*60 + "\n")
    
    print("Quality Scores:")
    for item in comparison['metrics_comparison']['quality_scores']:
        print(f"   {item['alternative']}: {item['value']:.1f}")
    
    print("\nConflict Counts:")
    for item in comparison['metrics_comparison']['conflict_counts']:
        print(f"   {item['alternative']}: {item['value']}")
    
    print("\nWorkload Balance (σ):")
    for item in comparison['metrics_comparison']['workload_balance']:
        print(f"   {item['alternative']}: {item['value']:.2f}")
    
    print("\n\n" + "="*60)
    print("✅ TEST COMPLETE!")
    print("="*60)
    
    # Cleanup option
    print("\nℹ️  Test timetables created. They can be viewed in the database.")
    print("   To clean up, delete them manually or run the cleanup function.")
    
    return alternatives, comparison


if __name__ == '__main__':
    try:
        alternatives, comparison = test_multi_generation()
        
        print("\n\n🎉 All tests passed successfully!")
        
    except Exception as e:
        print(f"\n\n❌ Error during testing: {str(e)}")
        import traceback
        traceback.print_exc()
