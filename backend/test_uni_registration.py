import requests
import json

def test_registration():
    print("🚀 Testing Unified University Registration (HTTP)...")
    
    url = "http://127.0.0.1:8000/api/v1/universities/register/"
    
    # Unique data to avoid conflicts
    import time
    timestamp = int(time.time())
    email = f"admin_{timestamp}@test.com"
    code = f"UNI_{timestamp}"
    
    data = {
        "name": f"Test University {timestamp}",
        "code": code,
        "address": "123 Test Lane",
        "contact_email": f"info_{timestamp}@testuni.com",
        "contact_phone": "555-0123",
        "admin_email": email,
        "admin_password": "password123",
        "admin_first_name": "Test",
        "admin_last_name": "Admin"
    }
    
    try:
        response = requests.post(url, json=data)
        
        print(f"   Status Code: {response.status_code}")
        if response.status_code == 201:
            print("   ✅ Registration Successful")
            print(f"   Response: {json.dumps(response.json(), indent=2)}")
        else:
            print("   ❌ Registration Failed")
            with open("error.html", "w", encoding="utf-8") as f:
                f.write(response.text)
            print("   Saved error details to error.html")
            
    except requests.exceptions.ConnectionError:
        print("   ❌ Could not connect to server. Is it running on port 8000?")

if __name__ == "__main__":
    test_registration()
