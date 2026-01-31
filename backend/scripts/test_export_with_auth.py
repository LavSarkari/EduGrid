import requests
import json

BASE_URL = "http://localhost:8000"

# Step 1: Login to get token
print("Step 1: Logging in...")
login_response = requests.post(
    f"{BASE_URL}/api/v1/auth/login/",
    json={
        "email": "hod@example.com",  # Change if needed
        "password": "password123"     # Change if needed
    }
)

if login_response.status_code == 200:
    token = login_response.json()['access_token']
    print(f"✓ Login successful! Token: {token[:20]}...")
else:
    print(f"✗ Login failed: {login_response.status_code}")
    print(f"Response: {login_response.text}")
    exit(1)

# Step 2: Test export endpoint
print("\nStep 2: Testing export endpoint...")
export_response = requests.get(
    f"{BASE_URL}/api/v1/timetables/export/289/?format=pdf",
    headers={
        "Authorization": f"Bearer {token}"
    }
)

print(f"Status Code: {export_response.status_code}")
print(f"Headers: {dict(export_response.headers)}")

if export_response.status_code == 200:
    print(f"✓ Export successful!")
    print(f"Content-Type: {export_response.headers.get('Content-Type')}")
    print(f"Content-Length: {len(export_response.content)} bytes")
    print(f"Content-Disposition: {export_response.headers.get('Content-Disposition')}")
    
    # Save the file
    with open('test_export.pdf', 'wb') as f:
        f.write(export_response.content)
    print("✓ Saved as test_export.pdf")
elif export_response.status_code == 404:
    print(f"✗ 404 Not Found!")
    print(f"Response: {export_response.text}")
else:
    print(f"✗ Error {export_response.status_code}")
    print(f"Response: {export_response.text}")
