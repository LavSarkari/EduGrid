
from django.core.management.base import BaseCommand
from faculty.models import RankWorkload, Faculty

class Command(BaseCommand):
    help = 'Seeds default rank-wise workload settings based on NEP 2020 guidelines'

    def handle(self, *args, **kwargs):
        self.stdout.write('Seeding Rank Workloads...')
        
        # Default settings (NEP/UGC oriented)
        defaults = [
            {
                'rank': 'Professor',
                'min': 8,
                'target': 10,
                'max': 14
            },
            {
                'rank': 'Associate Professor',
                'min': 12,
                'target': 14,
                'max': 16
            },
            {
                'rank': 'Assistant Professor',
                'min': 16,
                'target': 18,
                'max': 22
            },
            {
                'rank': 'Head of Department',
                'min': 4,
                'target': 6,
                'max': 8
            },
            {
                'rank': 'Lecturer',
                'min': 18,
                'target': 20,
                'max': 24
            }
        ]
        
        created_count = 0
        updated_count = 0
        
        for data in defaults:
            obj, created = RankWorkload.objects.get_or_create(
                rank=data['rank'],
                defaults={
                    'min_workload': data['min'],
                    'target_workload': data['target'],
                    'max_workload': data['max']
                }
            )
            
            if created:
                self.stdout.write(self.style.SUCCESS(f"Created: {data['rank']}"))
                created_count += 1
            else:
                self.stdout.write(f"Already exists: {data['rank']}")
                
        self.stdout.write(self.style.SUCCESS(f"Done! Created: {created_count}"))
