import os, sys, django

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'edugrid_backend.settings')
django.setup()

from faculty.models import RankWorkload, Faculty

def seed_workloads():
    print("Seeding Rank Workloads (NEP 2020 Defaults)...")
    
    defaults = [
        {
            'rank': 'Professor',
            'min': 12,
            'max': 16,
            'target': 14
        },
        {
            'rank': 'Associate Professor',
            'min': 12,
            'max': 16,
            'target': 14
        },
        {
            'rank': 'Assistant Professor',
            'min': 14,
            'max': 18,
            'target': 16
        },
        {
            'rank': 'Lecturer',
            'min': 16,
            'max': 20,
            'target': 18
        },
        {
            'rank': 'Head of Department',
            'min': 6,
            'max': 10,
            'target': 8
        }
    ]
    
    for d in defaults:
        obj, created = RankWorkload.objects.get_or_create(
            rank=d['rank'],
            defaults={
                'min_workload': d['min'],
                'max_workload': d['max'],
                'target_workload': d['target']
            }
        )
        if created:
            print(f"Created: {d['rank']} (Target: {d['target']}h)")
        else:
            print(f"Exists: {d['rank']} (Target: {obj.target_workload}h)")
            
    print("Done!")

if __name__ == "__main__":
    seed_workloads()
