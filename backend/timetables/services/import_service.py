import csv
import openpyxl
from django.db.models import Q
from faculty.models import Faculty
from subjects.models import Subject
from rooms.models import Room
from universities.models import Department
# Assuming Batch model exists, if not we will skip it for now or check imports
from batches.models import Batch
from accounts.models import User

class TimetableImportService:
    def __init__(self, department_id):
        self.department_id = department_id
        self.department = Department.objects.get(id=department_id)

    def parse_file(self, file):
        """
        Parses Excel or CSV file for Master Data Import.
        Expected Sheets (Excel): 'Faculty', 'Subjects', 'Rooms', 'Batches'
        Expected Headers (CSV): Inferred from content
        """
        result = {
            'faculty': [],
            'subjects': [],
            'rooms': [],
            'batches': []
        }

        if file.name.endswith('.xlsx'):
            wb = openpyxl.load_workbook(file)
            if 'Faculty' in wb.sheetnames:
                result['faculty'] = self._sheet_to_list(wb['Faculty'])
            if 'Subjects' in wb.sheetnames:
                result['subjects'] = self._sheet_to_list(wb['Subjects'])
            if 'Rooms' in wb.sheetnames:
                result['rooms'] = self._sheet_to_list(wb['Rooms'])
            if 'Batches' in wb.sheetnames:
                result['batches'] = self._sheet_to_list(wb['Batches'])
        
        elif file.name.endswith('.csv'):
            # Parse CSV and detect type
            data = self._parse_csv(file)
            if data:
                csv_type = self._detect_csv_type(data[0].keys())
                if csv_type:
                    result[csv_type] = data
        
        else:
            raise ValueError("Master Import requires an Excel (.xlsx) or CSV (.csv) file.")
            
        return result

    def _parse_csv(self, file):
        """Parses a CSV file into a list of dictionaries"""
        try:
            decoded_file = file.read().decode('utf-8').splitlines()
            reader = csv.DictReader(decoded_file)
            data = []
            for row in reader:
                # Filter out empty keys/values
                clean_row = {k.strip(): v for k, v in row.items() if k and v}
                if clean_row:
                    data.append(clean_row)
            return data
        except Exception as e:
            raise ValueError(f"Failed to parse CSV: {str(e)}")

    def _detect_csv_type(self, headers):
        """Detects the type of data based on headers"""
        headers = set(h.lower() for h in headers)
        
        if 'rank' in headers or 'email' in headers:
            return 'faculty'
        if 'credits' in headers or 'lectures per week' in headers:
            return 'subjects'
        if 'capacity' in headers:
            return 'rooms'
        if 'program' in headers or 'section' in headers:
            return 'batches'
        return None

    def _sheet_to_list(self, sheet):
        rows = list(sheet.values)
        if not rows:
            return []
        headers = rows[0]
        data = []
        for row in rows[1:]:
            # Filter out None keys (empty columns)
            row_dict = {}
            for h, v in zip(headers, row):
                if h and v is not None:
                    row_dict[str(h).strip()] = v
            if row_dict:
                data.append(row_dict)
        return data

    def validate_data(self, parsed_data):
        """
        Validates the parsed data and prepares a summary report.
        """
        report = {
            'summary': {
                'faculty': len(parsed_data.get('faculty', [])),
                'subjects': len(parsed_data.get('subjects', [])),
                'rooms': len(parsed_data.get('rooms', [])),
                'batches': len(parsed_data.get('batches', [])),
            },
            'errors': [],
            'preview': parsed_data # Return data for frontend preview
        }

        # Basic validation (e.g., check for required fields)
        for i, row in enumerate(parsed_data.get('faculty', [])):
            if not row.get('Name') or not row.get('Email'):
                report['errors'].append(f"Faculty Row {i+1}: Missing Name or Email")

        for i, row in enumerate(parsed_data.get('subjects', [])):
            if not row.get('Name') or not row.get('Code'):
                report['errors'].append(f"Subject Row {i+1}: Missing Name or Code")

        for i, row in enumerate(parsed_data.get('rooms', [])):
            if not row.get('Code'):
                report['errors'].append(f"Room Row {i+1}: Missing Code")

        return report

    def execute_import(self, data, mappings=None, enriched_data=None):
        """
        Executes the bulk import of entities.
        """
        created_counts = {
            'faculty': 0,
            'subjects': 0,
            'rooms': 0,
            'batches': 0
        }
        errors = []

        # 1. Import Faculty
        for row in data.get('faculty', []):
            try:
                email = row.get('Email')
                faculty, created = Faculty.objects.get_or_create(
                    department=self.department,
                    email=email,
                    defaults={
                        'name': row.get('Name'),
                        'rank': row.get('Rank', 'lecturer').lower().replace(' ', '_'),
                        'faculty_id': row.get('ID', '')
                    }
                )
                
                # Create User account if it doesn't exist
                if email:
                    user_created = False
                    user = User.objects.filter(email=email).first()
                    if not user:
                        username = email.split('@')[0]
                        # Ensure username uniqueness
                        base_username = username
                        counter = 1
                        while User.objects.filter(username=username).exists():
                            username = f"{base_username}{counter}"
                            counter += 1
                            
                        # Split name into first and last name
                        name_parts = row.get('Name').split(' ', 1)
                        first_name = name_parts[0]
                        last_name = name_parts[1] if len(name_parts) > 1 else ''

                        user = User.objects.create_user(
                            username=username,
                            email=email,
                            password='TeacherPassword123!',
                            role='teacher',
                            first_name=first_name,
                            last_name=last_name
                        )
                        user_created = True
                    
                    # Link User to Faculty
                    if not faculty.user:
                        faculty.user = user
                        if user_created:
                            faculty.plain_text_password = 'TeacherPassword123!'
                        faculty.save()
                        
                created_counts['faculty'] += 1
            except Exception as e:
                errors.append(f"Failed to create faculty {row.get('Name')}: {str(e)}")

        # 2. Import Subjects
        for row in data.get('subjects', []):
            try:
                is_lab = str(row.get('Is Lab', 'No')).lower() in ['yes', 'true', '1']
                Subject.objects.get_or_create(
                    department=self.department,
                    code=row.get('Code'),
                    defaults={
                        'name': row.get('Name'),
                        'credits': int(row.get('Credits', 3)),
                        'subject_type': row.get('Type', 'Lecture'),
                        'lectures_per_week': int(row.get('Lectures Per Week', 3)),
                        'is_lab': is_lab,
                        'lab_duration': int(row.get('Lab Duration', 2)) if is_lab else 0
                    }
                )
                created_counts['subjects'] += 1
            except Exception as e:
                errors.append(f"Failed to create subject {row.get('Name')}: {str(e)}")

        # 3. Import Rooms
        for row in data.get('rooms', []):
            try:
                Room.objects.get_or_create(
                    department=self.department,
                    code=row.get('Code'),
                    defaults={
                        'capacity': int(row.get('Capacity', 40)),
                        'room_type': row.get('Type', 'Lecture')
                    }
                )
                created_counts['rooms'] += 1
            except Exception as e:
                errors.append(f"Failed to create room {row.get('Code')}: {str(e)}")

        # 4. Import Batches
        for row in data.get('batches', []):
            try:
                Batch.objects.get_or_create(
                    department=self.department,
                    code=row.get('Code'),
                    defaults={
                        'program': row.get('Program', 'General'),
                        'year': int(row.get('Year', 1)),
                        'section': row.get('Section', 'A'),
                        'student_count': int(row.get('Count', 60))
                    }
                )
                created_counts['batches'] += 1
            except Exception as e:
                errors.append(f"Failed to create batch {row.get('Code')}: {str(e)}")

        return {
            'message': "Master Data Import Completed",
            'created': created_counts,
            'errors': errors
        }

    def _create_new_entities(self, enriched_data):
        pass # Not needed for direct master import
