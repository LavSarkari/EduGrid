import os
import django
import sys

sys.path.append(os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'edugrid_backend.settings')
django.setup()

from django.urls import get_resolver

def print_urls(urlpatterns, prefix=''):
    for entry in urlpatterns:
        if hasattr(entry, 'url_patterns'):
            # It's an include
            new_prefix = prefix + str(entry.pattern)
            print_urls(entry.url_patterns, new_prefix)
        else:
            # It's a view
            url = prefix + str(entry.pattern)
            if 'available-teachers' in url:
                print(f"FOUND: {url} -> {entry.callback}")

resolver = get_resolver()
print("Searching for available-teachers URL...")
print_urls(resolver.url_patterns)
