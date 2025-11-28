"""
Teacher Availability Checker Service

This service determines which teachers are available for a given time slot
and can teach a specific subject.

This is a NEW service and doesn't modify any existing timetable generation logic.
"""

from typing import List, Dict, Optional
from django.db.models import Q, Count
from collections import defaultdict

from ..models import TimetableCell, Timetable
from faculty.models import Faculty, FacultySubject, FacultyWorkloadConstraints
from subjects.models import Subject
from .conflict_detector import TimetableConflictDetector


class AvailabilityChecker:
    """
    Service for checking teacher availability for timetable slots.
    
    Provides information about which teachers can be assigned to specific
    time slots based on their schedule, expertise, and workload.
    """
    
    def __init__(self, timetable_id: int = None):
        """
        Initialize the availability checker.
        
        Args:
            timetable_id: ID of the timetable being edited
        """
        self.timetable_id = timetable_id
        self.timetable = None
        self.conflict_detector = TimetableConflictDetector(timetable_id)
        
        if timetable_id:
            try:
                self.timetable = Timetable.objects.get(id=timetable_id)
            except Timetable.DoesNotExist:
                pass
    
    def get_available_teachers(
        self,
        day: str,
        period: int,
        subject_id: int = None,
        batch_id: int = None
    ) -> Dict[str, List[Dict]]:
        """
        Get lists of available and busy teachers for a specific slot.
        
        Args:
            day: Day of week
            period: Period number
            subject_id: Optional subject ID to filter teachers who can teach it
            batch_id: Optional batch ID for department filtering
            
        Returns:
            Dictionary with 'available' and 'busy' teacher lists
        """
        available_teachers = []
        busy_teachers = []
        
        # Get all teachers (optionally filtered by subject)
        if subject_id:
            # Teachers who can teach this subject
            teacher_ids = FacultySubject.objects.filter(
                subject_id=subject_id
            ).values_list('faculty_id', flat=True)
            teachers = Faculty.objects.filter(id__in=teacher_ids)
        elif batch_id and self.timetable:
            # Teachers from the same department as the batch
            from batches.models import Batch
            try:
                batch = Batch.objects.get(id=batch_id)
                teachers = Faculty.objects.filter(department_id=batch.department_id)
            except Batch.DoesNotExist:
                teachers = Faculty.objects.all()
        else:
            teachers = Faculty.objects.all()
        
        # Check each teacher
        for teacher in teachers:
            # Check if teacher is busy
            has_conflict, conflict_details = self.conflict_detector.check_teacher_conflict(
                teacher.id, day, period
            )
            
            # Get workload info
            workload_info = self._get_workload_info(teacher.id, day)
            
            teacher_data = {
                'id': teacher.id,
                'name': teacher.name,
                'email': teacher.email,
                'rank': teacher.rank,
                'current_weekly_load': workload_info['weekly_hours'],
                'current_daily_load': workload_info['daily_hours'],
                'max_weekly_load': workload_info['max_weekly'],
                'max_daily_load': workload_info['max_daily'],
            }
            
            if has_conflict:
                # Teacher is busy
                teacher_data['status'] = 'busy'
                teacher_data['reason'] = conflict_details['message']
                teacher_data['conflict_details'] = conflict_details['details']
                busy_teachers.append(teacher_data)
            else:
                # Teacher is available
                teacher_data['status'] = 'available'
                
                # Add subjects this teacher can teach (if relevant)
                if not subject_id:
                    can_teach = FacultySubject.objects.filter(
                        faculty_id=teacher.id
                    ).select_related('subject').values_list('subject__id', 'subject__name')
                    teacher_data['can_teach_subjects'] = [
                        {'id': s[0], 'name': s[1]} for s in can_teach
                    ]
                
                available_teachers.append(teacher_data)
        
        # Sort available teachers by current load (least loaded first)
        available_teachers.sort(key=lambda t: t['current_weekly_load'])
        
        return {
            'available': available_teachers,
            'busy': busy_teachers
        }
    
    def get_available_subjects(self, batch_id: int = None) -> List[Dict]:
        """
        Get subjects available for the timetable's batch and semester.
        
        Args:
            batch_id: Optional batch ID to get curriculum subjects
            
        Returns:
            List of subject dictionaries with teacher information
        """
        if not self.timetable:
            return []
        
        from curriculum.models import Curriculum
        from batches.models import Batch
        
        # Get batch info
        batch = self.timetable.batch if batch_id is None else Batch.objects.filter(id=batch_id).first()
        if not batch:
            return []
        
        # Get subjects from curriculum
        curriculum_entries = Curriculum.objects.filter(
            course_id=batch.course_id,
            year=batch.year,
            semester=self.timetable.semester
        ).select_related('subject')
        
        subjects = []
        for entry in curriculum_entries:
            subject = entry.subject
            
            # Get teachers who can teach this subject
            available_teachers = FacultySubject.objects.filter(
                subject=subject
            ).values_list('faculty_id', flat=True)
            
            subjects.append({
                'id': subject.id,
                'name': subject.name,
                'code': subject.code,
                'credits': subject.credits,
                'is_lab': subject.is_lab,
                'available_teachers': list(available_teachers),
                'teacher_count': len(available_teachers)
            })
        
        return subjects
    
    def _get_workload_info(self, teacher_id: int, day: str = None) -> Dict:
        """
        Get workload information for a teacher.
        
        Args:
            teacher_id: ID of the teacher
            day: Optional day to check daily load
            
        Returns:
            Dictionary with workload information
        """
        # Get constraints
        try:
            constraints = FacultyWorkloadConstraints.objects.get(faculty_id=teacher_id)
            max_weekly = constraints.max_hours_per_week
            max_daily = constraints.max_hours_per_day or 6
        except FacultyWorkloadConstraints.DoesNotExist:
            max_weekly = 16  # Default
            max_daily = 6    # Default
        
        # Count weekly hours
        weekly_cells = TimetableCell.objects.filter(
            faculty_id=teacher_id,
            is_break=False,
            timetable__status__in=['APPROVED', 'ACTIVE', 'DRAFT']
        )
        
        if self.timetable and self.timetable.semester:
            weekly_cells = weekly_cells.filter(timetable__semester=self.timetable.semester)
        
        weekly_hours = weekly_cells.count()
        
        # Count daily hours
        daily_hours = 0
        if day:
            daily_hours = weekly_cells.filter(day=day).count()
        
        return {
            'weekly_hours': weekly_hours,
            'daily_hours': daily_hours,
            'max_weekly': max_weekly,
            'max_daily': max_daily
        }
    
    def get_teacher_schedule(self, teacher_id: int) -> Dict:
        """
        Get the full schedule for a teacher.
        
        Args:
            teacher_id: ID of the teacher
            
        Returns:
            Dictionary with schedule information organized by day and period
        """
        cells = TimetableCell.objects.filter(
            faculty_id=teacher_id,
            is_break=False,
            timetable__status__in=['APPROVED', 'ACTIVE', 'DRAFT']
        ).select_related('timetable', 'timetable__batch', 'subject', 'room')
        
        if self.timetable and self.timetable.semester:
            cells = cells.filter(timetable__semester=self.timetable.semester)
        
        # Organize by day and period
        schedule = defaultdict(lambda: defaultdict(list))
        
        for cell in cells:
            schedule[cell.day][cell.period].append({
                'batch': cell.timetable.batch.code if cell.timetable.batch else 'Unknown',
                'subject': cell.subject.name if cell.subject else cell.subject_name or 'Unknown',
                'room': cell.room.code if cell.room else 'N/A',
                'timetable_id': cell.timetable_id
            })
        
        return dict(schedule)
