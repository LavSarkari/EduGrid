"""
Django management command to fix user roles
"""
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model

User = get_user_model()


class Command(BaseCommand):
    help = 'Fix user roles to match expected values'

    def handle(self, *args, **options):
        self.stdout.write('Fixing user roles...')
        
        # Fix university admin
        try:
            uni_admin = User.objects.get(email='admin@college.edu')
            if uni_admin.role != 'university_admin':
                uni_admin.role = 'university_admin'
                uni_admin.save()
                self.stdout.write(self.style.SUCCESS(f'Fixed {uni_admin.email} role to university_admin'))
            else:
                self.stdout.write(self.style.WARNING(f'{uni_admin.email} already has correct role'))
        except User.DoesNotExist:
            self.stdout.write(self.style.ERROR(f'User admin@college.edu not found'))
        
        # Fix HoD
        try:
            hod = User.objects.get(email='hod@college.edu')
            if hod.role != 'hod':
                hod.role = 'hod'
                hod.save()
                self.stdout.write(self.style.SUCCESS(f'Fixed {hod.email} role to hod'))
            else:
                self.stdout.write(self.style.WARNING(f'{hod.email} already has correct role'))
        except User.DoesNotExist:
            self.stdout.write(self.style.ERROR(f'User hod@college.edu not found'))
        
        # Fix teacher
        try:
            teacher = User.objects.get(email='teacher@college.edu')
            if teacher.role != 'teacher':
                teacher.role = 'teacher'
                teacher.save()
                self.stdout.write(self.style.SUCCESS(f'Fixed {teacher.email} role to teacher'))
            else:
                self.stdout.write(self.style.WARNING(f'{teacher.email} already has correct role'))
        except User.DoesNotExist:
            self.stdout.write(self.style.ERROR(f'User teacher@college.edu not found'))
        
        self.stdout.write(self.style.SUCCESS('\nRole fixing complete!'))

