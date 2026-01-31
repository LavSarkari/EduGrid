import requests

BASE_URL = "http://localhost:8000"

# Test export endpoint without auth (should get 401, not 404!)
print("Testing export endpoint (expecting 401 Unauthorized, NOT 404)...")
export_response = requests.get(
    f"{BASE_URL}/api/v1/timetables/export/289/?format=pdf"
)

print(f"Status Code: {export_response.status_code}")
print(f"Response: {export_response.text[:200]}")

if export_response.status_code == 401:
    print("\n✓✓✓ SUCCESS! Got 401 (Unauthorized) - URL routing is WORKING!")
    print("The endpoint is reachable. The 404 issue is FIXED!")
elif export_response.status_code == 404:
    print("\n✗✗✗ FAILED! Still getting 404 - URL routing broken")
else:
    print(f"\n? Unexpected status: {export_response.status_code}")
