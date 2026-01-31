import os
import django
import sys

# Setup Django environment
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'edugrid_backend.settings')
django.setup()

from faculty.models import RankWorkload, Faculty

def check_and_seed_rank_workloads():
    print("Checking Rank Workload data...")
    workloads = RankWorkload.objects.all()
    
    if workloads.exists():
        print(f"Found {workloads.count()} rank workload entries:")
        for w in workloads:
            print(f"- {w.rank}: {w.min_workload}-{w.max_workload} hours (Target: {w.target_workload})")
    else:
        print("No rank workload data found. Seeding defaults...")
        defaults = [
            {'rank': 'Professor', 'min': 8, 'max': 14, 'target': 12},
            {'rank': 'Associate Professor', 'min': 10, 'max': 16, 'target': 14},
            {'rank': 'Assistant Professor', 'min': 12, 'max': 18, 'target': 16},
            {'rank': 'Lecturer', 'min': 14, 'max': 20, 'target': 18},
            {'rank': 'Head of Department', 'min': 6, 'max': 12, 'target': 8},
        ]
        
        for d in defaults:
            RankWorkload.objects.create(
                rank=d['rank'],
                min_workload=d['min'],
                max_workload=d['max'],
                target_workload=d['target']
            )
        print("✅ Seeded default rank workloads.")

if __name__ == "__main__":
    check_and_seed_rank_workloads()
