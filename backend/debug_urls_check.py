import os
import django
from django.urls import resolve, reverse
from django.conf import settings

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'edugrid_backend.settings')
django.setup()

def check_url(path):
    print(f"\nChecking path: {path}")
    try:
        resolver_match = resolve(path)
        print(f"  Resolved to view: {resolver_match.func.__name__}")
        print(f"  URL Name: {resolver_match.url_name}")
        print(f"  App Name: {resolver_match.app_name}")
        print(f"  Args: {resolver_match.args}")
        print(f"  Kwargs: {resolver_match.kwargs}")
    except Exception as e:
        print(f"  FAILED to resolve: {e}")

# Check the problematic URL (updated)
check_url('/api/v1/timetables/export/289/')

# Check a known working URL
check_url('/api/v1/timetables/293/available-teachers/')

# List all patterns in timetables
from django.urls import get_resolver
resolver = get_resolver()
with open('urls_check_result.txt', 'w', encoding='utf-8') as f:
    f.write("Checking path: /api/v1/timetables/export/289/\n")
    try:
        resolver_match = resolve('/api/v1/timetables/export/289/')
        f.write(f"  Resolved to view: {resolver_match.func.__name__}\n")
        f.write(f"  URL Name: {resolver_match.url_name}\n")
    except Exception as e:
        f.write(f"  FAILED to resolve: {e}\n")

    f.write("\nListing all patterns under /api/v1/timetables/:\n")
    for pattern in resolver.url_patterns:
        if str(pattern.pattern) == 'api/v1/':
            for sub_pattern in pattern.url_patterns:
                if str(sub_pattern.pattern) == 'timetables/':
                    for t_pattern in sub_pattern.url_patterns:
                        f.write(f"  {t_pattern.pattern} -> {t_pattern.name}\n")

