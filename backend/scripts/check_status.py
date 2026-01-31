import urllib.request
import urllib.error

url = 'http://localhost:8000/api/v1/timetables/export/289/'
print(f"Checking {url}...")
try:
    resp = urllib.request.urlopen(url)
    print(f"Status: {resp.getcode()}")
except urllib.error.HTTPError as e:
    print(f"Status: {e.code}")
    print(f"Reason: {e.reason}")
except Exception as e:
    print(f"Error: {e}")
