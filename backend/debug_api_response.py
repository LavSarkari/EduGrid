import os
import django
import sys
import json

sys.path.append(os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'edugrid_backend.settings')
django.setup()

from rest_framework.test import APIClient
from django.contrib.auth import get_user_model

try:
    User = get_user_model()
    user = User.objects.first()
    if not user:
        print("No users found!")
        sys.exit(1)
        
    print(f"Testing as user: {user.email}")
    
    client = APIClient()
    client.force_authenticate(user=user)
    
    # Use a known valid ID, e.g. 293
    response = client.get('/api/v1/timetables/293/')
    
    if response.status_code == 200:
        data = response.data
        print("Response keys:", data.keys())
        if 'id' in data:
            print(f"ID found: {data['id']}")
        else:
            print("ID MISSING in response!")
    else:
        print(f"Request failed: {response.status_code}")
        print(response.data)

except Exception as e:
    print(f"Error: {e}")
