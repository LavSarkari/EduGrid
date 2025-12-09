import os, sys, django
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'edugrid_backend.settings')
django.setup()
from django.contrib.auth import get_user_model
User = get_user_model()
hods = User.objects.filter(role='hod')
print(f"Total HODs: {hods.count()}")
for h in hods:
    print(f"HOD: {h.email}, Onboarding Completed: {h.onboarding_completed}")
    if not h.onboarding_completed:
        print("❌ FAIL: ONBOARDING NOT COMPLETED")
