import pandas as pd
import io

class ImportService:
    @staticmethod
    def parse_file(file, file_type):
        """
        Parses CSV or Excel file and returns a list of dictionaries.
        """
        try:
            if file_type == 'csv':
                df = pd.read_csv(file)
            elif file_type == 'xlsx':
                df = pd.read_excel(file)
            else:
                raise ValueError("Unsupported file type")
            
            # Replace NaN with None for JSON compatibility
            df = df.where(pd.notnull(df), None)
            
            return df.to_dict(orient='records')
        except Exception as e:
            raise ValueError(f"Error parsing file: {str(e)}")

    @staticmethod
    def get_template_data(import_type):
        """
        Returns headers and sample data for a given import type.
        """
        templates = {
            'faculty': {
                'headers': ['name', 'email', 'faculty_id', 'rank', 'primary_subject'],
                'sample': [
                    {'name': 'John Doe', 'email': 'john@example.com', 'faculty_id': 'FAC001', 'rank': 'Professor', 'primary_subject': 'Computer Science'}
                ]
            },
            'rooms': {
                'headers': ['code', 'capacity', 'room_type', 'is_shared'],
                'sample': [
                    {'code': 'R101', 'capacity': 60, 'room_type': 'Lecture', 'is_shared': False}
                ]
            },
            'batches': {
                'headers': ['code', 'program', 'year', 'section', 'student_count'],
                'sample': [
                    {'code': 'CS-2025-A', 'program': 'B.Tech CS', 'year': 2, 'section': 'A', 'student_count': 60}
                ]
            },
            'subjects': {
                'headers': ['name', 'code', 'credits', 'lectures_per_week', 'is_lab', 'lab_duration'],
                'sample': [
                    {'name': 'Intro to CS', 'code': 'CS101', 'credits': 4, 'lectures_per_week': 3, 'is_lab': False, 'lab_duration': 0}
                ]
            }
        }
        return templates.get(import_type)
