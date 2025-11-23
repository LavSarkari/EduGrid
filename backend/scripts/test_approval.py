
import os
import sys
sys.path.append(os.getcwd())
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'edugrid_backend.settings')
django.setup()

from timetables.models import Timetable
from rest_framework.test import APIClient
from accounts.models import User

# Setup
user = User.objects.get(email='hod.cs@techuni.edu.in')
client = APIClient()
client.force_authenticate(user=user)

# Create dummy timetables
t1 = Timetable.objects.create(title="T1", batch_id=9, owner=user, status='DRAFT')
t2 = Timetable.objects.create(title="T2", batch_id=9, owner=user, status='DRAFT')
t3 = Timetable.objects.create(title="T3", batch_id=9, owner=user, status='DRAFT')

print(f"Created: {t1.id}, {t2.id}, {t3.id}")

# Approve T1, Archive T2, T3
data = {
    'alternatives_to_delete': [t2.id, t3.id]
}

response = client.post(
    f'/api/v1/timetables/{t1.id}/approve/',
    data=data,
    format='json'
)
print(f"Response: {response.status_code}")
print(f"Response Data: {response.data}")

# Verify
t1.refresh_from_db()
t2.refresh_from_db()
t3.refresh_from_db()

print(f"T1 Status: {t1.status}")
print(f"T2 Status: {t2.status}")
print(f"T3 Status: {t3.status}")
