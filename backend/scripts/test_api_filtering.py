import requests
import json

BASE_URL = "http://127.0.0.1:8000/api/v1"

def test_filtering():
    # 1. Login
    print("Logging in as HOD CSE...")
    resp = requests.post(f"{BASE_URL}/auth/login/", json={
        "email": "hod.cse@smslucknow.ac.in",
        "password": "HodPassword123!"
    })
    
    if resp.status_code != 200:
        print(f"Login failed: {resp.text}")
        return
        
    token = resp.json()['access_token']
    print("Login successful.")
    
    # 2. Get Subjects
    print("\nFetching subjects...")
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.get(f"{BASE_URL}/subjects/", headers=headers)
    
    if resp.status_code != 200:
        print(f"Failed to fetch subjects: {resp.text}")
        return
        
    subjects = resp.json()
    # Handle pagination if present
    if isinstance(subjects, dict) and 'results' in subjects:
        subjects = subjects['results']
        
    print(f"Received {len(subjects)} subjects.")
    for s in subjects:
        print(f" - {s['code']}: {s['name']}")
        
    # Check for BCA subject
    bca_found = any('BCA' in (s.get('code') or '') for s in subjects)
    print(f"\nBCA subjects found? {bca_found}")

if __name__ == "__main__":
    test_filtering()
