
import os
import sys
import django

# Setup Django environment
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'edugrid_backend.settings')
django.setup()

from subjects.models import Subject

def check_electives():
    print("\nChecking Elective Subjects in Database...")
    
    electives = Subject.objects.filter(is_elective=True)
    
    if not electives.exists():
        print("❌ No elective subjects found in the database!")
        print("   -> Please Import the updated 'subjects.csv' via the Admin Panel.")
        return

    print(f"{'ID':<5} {'Name':<35} {'Code':<10} {'Sem':<5} {'Basket':<6}")
    print("-" * 70)
    for subj in electives:
        print(f"{subj.id:<5} {subj.name:<35} {subj.code:<10} {subj.semester:<5} {subj.basket_id:<6}")
    
    print(f"\n✅ Found {electives.count()} elective subjects.")
    
    # Check specifically for the new IITR subjects
    new_subjects = ['Deep Learning', 'Natural Language Processing', 'Computer Vision']
    found_count = Subject.objects.filter(name__in=new_subjects, is_elective=True).count()
    
    if found_count == 3:
        print("✅ New IITR Electives (DL, NLP, CV) are present and marked as Elective.")
    else:
        print(f"⚠️ Only {found_count}/3 new IITR electives found. Did you re-import 'subjects.csv'?")

if __name__ == '__main__':
    check_electives()
