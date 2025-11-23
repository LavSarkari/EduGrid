import os
import django
import sys

sys.path.append(r'c:\Users\LavSarkari\Desktop\edugrid\backend')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'edugrid_backend.settings')
django.setup()

from django.contrib.auth import get_user_model
from universities.models import Department
from batches.models import Batch

User = get_user_model()

def check_hod_data():
    print("\n🔍 Checking HOD Data...")
    
    try:
        hod = User.objects.get(username='hod_cs')
        print(f"✅ Found HOD: {hod.username} (Role: {hod.role})")
        
        try:
            dept = Department.objects.get(hod=hod)
            print(f"✅ Found Department: {dept.name} (Code: {dept.code})")
            
            batches = Batch.objects.filter(department=dept)
            print(f"✅ Found {batches.count()} batches for this department:")
            for b in batches:
                print(f"   - {b.code} (Year {b.year}, Section {b.section})")
                
        except Department.DoesNotExist:
            print("❌ ERROR: No department found for this HOD!")
            
    except User.DoesNotExist:
        print("❌ ERROR: User 'hod_cs' not found!")

if __name__ == '__main__':
    check_hod_data()
