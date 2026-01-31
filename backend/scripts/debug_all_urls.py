import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'edugrid_backend.settings')
django.setup()

from django.urls import get_resolver

resolver = get_resolver()

print("=" * 80)
print("ALL REGISTERED URL PATTERNS")
print("=" * 80)

def print_urls(resolver, prefix=''):
    for pattern in resolver.url_patterns:
        if hasattr(pattern, 'url_patterns'):
            # It's an include, recurse
            new_prefix = prefix + str(pattern.pattern)
            print_urls(pattern, new_prefix)
        else:
            full_pattern = prefix + str(pattern.pattern)
            name = pattern.name if hasattr(pattern, 'name') else 'NO NAME'
            print(f"{full_pattern:60} -> {name}")

print_urls(resolver)

print("\n" + "=" * 80)
print("TESTING SPECIFIC URL: /api/v1/timetables/export/289/")
print("=" * 80)

from django.urls import resolve
try:
    match = resolve('/api/v1/timetables/export/289/')
    print(f"✓ MATCHED!")
    print(f"  View function: {match.func}")
    print(f"  View name: {match.url_name}")
    print(f"  Kwargs: {match.kwargs}")
except Exception as e:
    print(f"✗ NOT MATCHED: {e}")
