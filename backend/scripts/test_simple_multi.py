"""
Simple test for multi-alternative timetable generation
"""
import os
import django
import sys

sys.path.append(r'c:\Users\LavSarkari\Desktop\edugrid\backend')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'edugrid_backend.settings')
django.setup()

from django.contrib.auth import get_user_model
from batches.models import Batch
from subjects.models import Subject
from faculty.models import Faculty
from rooms.models import Room
from universities.models import University, Department
from timetables.multi_generator import MultiTimetableGenerator

User = get_user_model()

def test_with_existing_data():
    """Test with existing database data"""
    
    print("\n🔧 Finding existing test data...")
    
    # Find our seeded batch (Y2-CS-A or Y2-CS-B)
    batch = Batch.objects.filter(code__startswith='Y2-CS').first()
    if not batch:
        print("❌ No Y2-CS batch found. Run seed_realistic_data.py first!")
        return
    
    # Find HOD or admin user
    hod_user = User.objects.filter(role='hod').first()
    if not hod_user:
        hod_user = User.objects.filter(role='university_admin').first()
    
    if not hod_user:
        print("❌ No HOD or admin user found.")
        return
    
    print(f"✅ Found batch: {batch.code}")
    print(f"✅ Found user: {hod_user.username}")
    
    print("\n" + "="*60)
    print("🚀 TESTING MULTI-ALTERNATIVE TIMETABLE GENERATION")
    print("="*60)
    
    # Configuration
    config = {
        'break_periods': [3],
        'max_iterations': 500,  # Reduced for faster testing
    }
    
    # Create generator
    generator = MultiTimetableGenerator(
        batch=batch,
        semester=1,
        owner=hod_user,
        special_classes=[],
        config=config
    )
    
    # Generate 4 alternatives
    print("\n📊 Generating 4 alternative timetables...")
    
    try:
        alternatives = generator.generate_alternatives(num_alternatives=4)
        
        if not alternatives:
            print("\n❌ No alternatives generated")
            return
        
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
        
        print("\n✅ TEST COMPLETE!")
        print(f"\nℹ️  {len(alternatives)} test timetables created in database")
        print("   You can view them in the admin panel or delete them manually")
        
        return alternatives
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return None


if __name__ == '__main__':
    print("\n🧪 MULTI-ALTERNATIVE TIMETABLE GENERATION TEST")
    print("="*60)
    
    alternatives = test_with_existing_data()
    
    if alternatives:
        print("\n🎉 All tests passed successfully!")
    else:
        print("\n⚠️  Test failed or no data available")
