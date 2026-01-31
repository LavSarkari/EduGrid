"""
API Testing Script for Timetable Edit Endpoints

Tests all 5 edit endpoints to verify they're working correctly.
Run this after logging in as HoD to get the access token.
"""

import requests
import json

# Configuration
BASE_URL = "http://localhost:8000/api/v1"
TOKEN = None  # Will be set after login

def login_as_hod():
    """Login and get access token"""
    response = requests.post(
        f"{BASE_URL}/auth/login/",
        json={
            "email": "hod.cse@smslucknow.ac.in",
            "password": "HodPassword123!"
        }
    )
    
    if response.status_code == 200:
        data = response.json()
        global TOKEN
        TOKEN = data['access_token']
        print("✅ Login successful!")
        print(f"Token: {TOKEN[:20]}...")
        return True
    else:
        print(f"❌ Login failed: {response.status_code}")
        print(response.text)
        return False

def get_headers():
    """Get authorization headers"""
    return {
        "Authorization": f"Bearer {TOKEN}",
        "Content-Type": "application/json"
    }

def test_get_timetables():
    """Get list of timetables to find a DRAFT one"""
    print("\n📋 Testing: Get Timetables List")
    response = requests.get(
        f"{BASE_URL}/timetables/",
        headers=get_headers(),
        params={"status": "DRAFT"}
    )
    
    if response.status_code == 200:
        timetables = response.json()
        print(f"✅ Found {len(timetables)} draft timetables")
        if timetables:
            tt = timetables[0]
            print(f"   Using Timetable ID: {tt.get('id')} - {tt.get('title', 'Untitled')}")
            return tt.get('id')
        else:
            print("⚠️  No draft timetables found. Create one first!")
            return None
    else:
        print(f"❌ Failed: {response.status_code}")
        print(response.text)
        return None

def test_available_teachers(timetable_id):
    """Test GET available teachers endpoint"""
    print("\n👨‍🏫 Testing: Get Available Teachers")
    response = requests.get(
        f"{BASE_URL}/timetables/{timetable_id}/available-teachers/",
        headers=get_headers(),
        params={"day": "Mon", "period": 1}
    )
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Available teachers: {len(data.get('available', []))}")
        print(f"✅ Busy teachers: {len(data.get('busy', []))}")
        
        if data.get('available'):
            teacher = data['available'][0]
            print(f"   Example: {teacher['name']} ({teacher['current_weekly_load']}/{teacher['max_weekly_load']} hrs)")
            return teacher['id']
        return None
    else:
        print(f"❌ Failed: {response.status_code}")
        print(response.text)
        return None

def test_available_subjects(timetable_id):
    """Test GET available subjects endpoint"""
    print("\n📚 Testing: Get Available Subjects")
    response = requests.get(
        f"{BASE_URL}/timetables/{timetable_id}/available-subjects/",
        headers=get_headers()
    )
    
    if response.status_code == 200:
        data = response.json()
        subjects = data.get('subjects', [])
        print(f"✅ Found {len(subjects)} subjects")
        if subjects:
            subj = subjects[0]
            print(f"   Example: {subj['name']} (Code: {subj['code']}, {subj['teacher_count']} teachers)")
        return True
    else:
        print(f"❌ Failed: {response.status_code}")
        print(response.text)
        return False

def test_validate_cell(timetable_id, teacher_id):
    """Test POST validate cell endpoint"""
    print("\n✔️  Testing: Validate Cell Update")
    response = requests.post(
        f"{BASE_URL}/timetables/{timetable_id}/cells/validate/",
        headers=get_headers(),
        json={
            "day": "Mon",
            "period": 1,
            "teacher_id": teacher_id
        }
    )
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Validation: {'VALID' if data['valid'] else 'INVALID'}")
        print(f"   Conflicts: {len(data.get('conflicts', []))}")
        print(f"   Warnings: {len(data.get('warnings', []))}")
        
        if data.get('conflicts'):
            print(f"   Conflict: {data['conflicts'][0]['message']}")
        
        return True
    else:
        print(f"❌ Failed: {response.status_code}")
        print(response.text)
        return False

def test_get_timetable_cells(timetable_id):
    """Get timetable cells to find one to update"""
    print("\n🔍 Getting timetable cells...")
    response = requests.get(
        f"{BASE_URL}/timetables/{timetable_id}/cells/",
        headers=get_headers()
    )
    
    if response.status_code == 200:
        cells = response.json()
        if cells:
            cell = cells[0]
            print(f"✅ Found cell ID: {cell['id']} ({cell['day']}-P{cell['period']})")
            return cell['id']
        return None
    else:
        print(f"❌ Failed to get cells: {response.status_code}")
        return None

def test_update_cell(timetable_id, cell_id, teacher_id):
    """Test PATCH update cell endpoint"""
    print(f"\n✏️  Testing: Update Cell {cell_id}")
    response = requests.patch(
        f"{BASE_URL}/timetables/{timetable_id}/cells/{cell_id}/",
        headers=get_headers(),
        json={"teacher_id": teacher_id}
    )
    
    if response.status_code == 200:
        data = response.json()
        if data.get('success'):
            print("✅ Cell updated successfully!")
            cell = data.get('cell', {})
            print(f"   Teacher: {cell.get('faculty_name')}")
        else:
            print(f"⚠️  Update had conflicts: {len(data.get('conflicts', []))}")
        return True
    elif response.status_code == 409:
        print("⚠️  Conflict detected (expected for busy teachers)")
        data = response.json()
        if data.get('conflicts'):
            print(f"   {data['conflicts'][0]['message']}")
        return True
    else:
        print(f"❌ Failed: {response.status_code}")
        print(response.text)
        return False

def test_teacher_schedule(timetable_id, teacher_id):
    """Test GET teacher schedule endpoint"""
    print(f"\n📅 Testing: Get Teacher Schedule")
    response = requests.get(
        f"{BASE_URL}/timetables/{timetable_id}/teacher-schedule/{teacher_id}/",
        headers=get_headers()
    )
    
    if response.status_code == 200:
        data = response.json()
        teacher = data.get('teacher', {})
        schedule = data.get('schedule', {})
        print(f"✅ Schedule for: {teacher.get('name')}")
        print(f"   Days scheduled: {len(schedule)}")
        return True
    else:
        print(f"❌ Failed: {response.status_code}")
        print(response.text)
        return False

def run_all_tests():
    """Run all API tests"""
    print("=" * 60)
    print("🧪 TIMETABLE EDIT API TESTING")
    print("=" * 60)
    
    # Step 1: Login
    if not login_as_hod():
        return
    
    # Step 2: Get a draft timetable
    timetable_id = test_get_timetables()
    if not timetable_id:
        return
    
    # Step 3: Test available teachers
    teacher_id = test_available_teachers(timetable_id)
    
    # Step 4: Test available subjects
    test_available_subjects(timetable_id)
    
    # Step 5: Test validate cell
    if teacher_id:
        test_validate_cell(timetable_id, teacher_id)
    
    # Step 6: Test get cells
    cell_id = test_get_timetable_cells(timetable_id)
    
    # Step 7: Test update cell (if we have cell and teacher)
    if cell_id and teacher_id:
        test_update_cell(timetable_id, cell_id, teacher_id)
    
    # Step 8: Test teacher schedule
    if teacher_id:
        test_teacher_schedule(timetable_id, teacher_id)
    
    print("\n" + "=" * 60)
    print("✅ TESTING COMPLETE!")
    print("=" * 60)

if __name__ == "__main__":
    run_all_tests()
