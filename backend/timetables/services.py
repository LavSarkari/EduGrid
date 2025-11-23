import random
from django.db import transaction, models
from batches.models import Batch
from subjects.models import Subject
from rooms.models import Room
from faculty.models import Faculty
from .models import Timetable, TimetableCell

DAYS = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri']
PERIODS = [1, 2, 3, 4, 5, 6]


class TimetableGenerator:
    """Service for generating timetables"""
    
    def generate_timetable(
        self,
        batch_id: int,
        title: str,
        owner,
        week: str = None,
        faculty_availability: dict = None,
        fixed_classes: list = None,
        leaves: list = None
    ) -> Timetable:
        """Generate a timetable using constraint-based algorithm"""
        
        batch = Batch.objects.get(id=batch_id)
        
        with transaction.atomic():
            # Create timetable
            timetable = Timetable.objects.create(
                title=title,
                batch=batch,
                owner=owner,
                week=week,
                is_approved=False
            )
            
            # Get all resources - filter by department if batch has department_id
            department_id = batch.department_id
            if department_id:
                # Get department-specific resources
                all_faculty = list(Faculty.objects.filter(department_id=department_id))
                # Get department rooms and shared rooms
                from universities.models import Department
                try:
                    department = Department.objects.get(id=department_id)
                    all_rooms = list(Room.objects.filter(
                        models.Q(department_id=department_id) | 
                        models.Q(is_shared=True) |
                        models.Q(university_id=department.university_id, is_shared=True)
                    ))
                except Department.DoesNotExist:
                    all_rooms = list(Room.objects.filter(department_id=department_id))
                
                # Get subjects from curriculum for this batch's course
                from curriculum.models import Curriculum
                if batch.course_id:
                    curriculum_subjects = Curriculum.objects.filter(course_id=batch.course_id).values_list('subject_id', flat=True).distinct()
                    all_subjects = list(Subject.objects.filter(id__in=curriculum_subjects))
                    # If no curriculum subjects found, fallback to all subjects (in case curriculum not set up yet)
                    if not all_subjects:
                        all_subjects = list(Subject.objects.all())
                else:
                    # Fallback: get all subjects
                    all_subjects = list(Subject.objects.all())
            else:
                # Fallback: get all resources (for backward compatibility)
                all_faculty = list(Faculty.objects.all())
                all_rooms = list(Room.objects.all())
                all_subjects = list(Subject.objects.all())
            
            if not all_faculty or not all_rooms or not all_subjects:
                raise ValueError("Insufficient data: Need faculty, rooms, and subjects. Please ensure onboarding data is complete.")
            
            cells = []
            faculty_schedule = {}  # {faculty_id: {day: period}}
            room_schedule = {}  # {room_id: {day: period}}
            
            # Apply fixed classes first
            if fixed_classes:
                for fixed in fixed_classes:
                    day = fixed.get('day')
                    period = fixed.get('period')
                    subject_id = fixed.get('subject_id')
                    room_id = fixed.get('room_id')
                    faculty_id = fixed.get('faculty_id')
                    
                    if all([day, period, subject_id, room_id, faculty_id]):
                        cell = TimetableCell(
                            timetable=timetable,
                            day=day,
                            period=period,
                            subject_id=subject_id,
                            room_id=room_id,
                            faculty_id=faculty_id
                        )
                        cells.append(cell)
                        
                        # Track usage
                        if faculty_id not in faculty_schedule:
                            faculty_schedule[faculty_id] = {}
                        faculty_schedule[faculty_id][day] = period
                        
                        if room_id not in room_schedule:
                            room_schedule[room_id] = {}
                        room_schedule[room_id][day] = period
            
            # Generate remaining cells
            subjects_to_assign = [s.id for s in all_subjects]
            classes_per_subject = 3  # Default: 3 classes per week per subject
            
            for subject_id in subjects_to_assign:
                subject = next(s for s in all_subjects if s.id == subject_id)
                
                # Find faculty teaching this subject - check both legacy subject field and FacultySubject relationships
                from faculty.models import FacultySubject
                faculty_with_subject = FacultySubject.objects.filter(
                    subject_id=subject_id,
                    faculty_id__in=[f.id for f in all_faculty]
                ).values_list('faculty_id', flat=True)
                
                # Get faculty by ID and also check legacy subject field
                available_faculty = [
                    f for f in all_faculty 
                    if f.id in faculty_with_subject or f.subject == subject.name
                ]
                
                if not available_faculty:
                    continue
                
                assigned = 0
                attempts = 0
                max_attempts = 100
                
                while assigned < classes_per_subject and attempts < max_attempts:
                    attempts += 1
                    
                    # Random day and period
                    day = random.choice(DAYS)
                    period = random.choice(PERIODS)
                    
                    # Check if slot is already taken
                    slot_taken = any(
                        c.day == day and c.period == period
                        for c in cells
                    )
                    if slot_taken:
                        continue
                    
                    # Check faculty availability
                    faculty = random.choice(available_faculty)
                    if faculty.id in faculty_schedule:
                        if day in faculty_schedule[faculty.id]:
                            if faculty_schedule[faculty.id][day] == period:
                                continue
                    
                    # Check leaves
                    if leaves:
                        on_leave = any(
                            l.get('faculty_id') == faculty.id and
                            l.get('day') == day
                            for l in leaves
                        )
                        if on_leave:
                            continue
                    
                    # Find suitable room
                    suitable_rooms = [
                        r for r in all_rooms
                        if r.room_type in ['Lecture', 'Lab']
                    ]
                    if not suitable_rooms:
                        continue
                    
                    room = random.choice(suitable_rooms)
                    
                    # Check room availability
                    if room.id in room_schedule:
                        if day in room_schedule[room.id]:
                            if room_schedule[room.id][day] == period:
                                continue
                    
                    # Create cell
                    cell = TimetableCell(
                        timetable=timetable,
                        day=day,
                        period=period,
                        subject=subject,
                        room=room,
                        faculty=faculty
                    )
                    cells.append(cell)
                    
                    # Update tracking
                    if faculty.id not in faculty_schedule:
                        faculty_schedule[faculty.id] = {}
                    faculty_schedule[faculty.id][day] = period
                    
                    if room.id not in room_schedule:
                        room_schedule[room.id] = {}
                    room_schedule[room.id][day] = period
                    
                    assigned += 1
            
            # Bulk create cells
            TimetableCell.objects.bulk_create(cells)
            
            # Detect conflicts
            from conflicts.services import ConflictDetector
            detector = ConflictDetector()
            detector.detect_and_create_conflicts(timetable.id)
            
            return timetable

