"""
Timetable Conflict Detection Service

This service checks for scheduling conflicts when editing timetable cells.
It validates teacher availability, room availability, and workload constraints.

This is a NEW service and doesn't modify any existing timetable generation logic.
"""

from typing import List, Dict, Optional, Tuple
from django.db.models import Q
from collections import defaultdict

from ..models import TimetableCell, Timetable
from faculty.models import Faculty, FacultyWorkloadConstraints
from rooms.models import Room
from subjects.models import Subject


class ConflictType:
    """Enumeration of conflict types"""
    TEACHER_CONFLICT = 'TEACHER_CONFLICT'
    ROOM_CONFLICT = 'ROOM_CONFLICT'
    WORKLOAD_EXCEEDED = 'WORKLOAD_EXCEEDED'
    INVALID_SUBJECT = 'INVALID_SUBJECT'


class ConflictSeverity:
    """Enumeration of conflict severity levels"""
    CRITICAL = 'CRITICAL'  # Must be fixed before saving
    WARNING = 'WARNING'    # Should be reviewed but can proceed
    INFO = 'INFO'          # Informational only


class TimetableConflictDetector:
    """
    Service for detecting scheduling conflicts in timetable edits.
    
    This service helps prevent double-booking teachers and rooms,
    and ensures workload constraints are respected.
    """
    
    def __init__(self, timetable_id: int = None):
        """
        Initialize the conflict detector.
        
        Args:
            timetable_id: ID of the timetable being edited (to exclude its own cells)
        """
        self.timetable_id = timetable_id
        self.timetable = None
        if timetable_id:
            try:
                self.timetable = Timetable.objects.get(id=timetable_id)
            except Timetable.DoesNotExist:
                pass
    
    def check_teacher_conflict(
        self, 
        teacher_id: int, 
        day: str, 
        period: int,
        exclude_cell_id: int = None
    ) -> Tuple[bool, Optional[Dict]]:
        """
        Check if a teacher is already scheduled at this time slot.
        
        Args:
            teacher_id: ID of the teacher
            day: Day of week (e.g., 'Mon')
            period: Period number
            exclude_cell_id: Cell ID to exclude from check (when updating existing cell)
            
        Returns:
            Tuple of (has_conflict: bool, conflict_details: dict or None)
        """
        # Find all cells where this teacher is scheduled at this time
        conflicting_cells = TimetableCell.objects.filter(
            faculty_id=teacher_id,
            day=day,
            period=period,
            is_break=False,  # Exclude break periods
            timetable__status__in=['APPROVED', 'ACTIVE', 'DRAFT']
        ).select_related('timetable', 'timetable__batch', 'subject')
        
        # Exclude the current timetable being edited
        if self.timetable_id:
            conflicting_cells = conflicting_cells.exclude(timetable_id=self.timetable_id)
            
            # Also exclude OTHER timetables for the SAME batch (mutually exclusive options)
            if self.timetable and self.timetable.batch_id:
                conflicting_cells = conflicting_cells.exclude(timetable__batch_id=self.timetable.batch_id)
        
        # Exclude specific cell if updating
        if exclude_cell_id:
            conflicting_cells = conflicting_cells.exclude(id=exclude_cell_id)
        
        if conflicting_cells.exists():
            cell = conflicting_cells.first()
            
            # Use WARNING severity for ALL conflicts to allow override
            severity = ConflictSeverity.WARNING
            is_draft = cell.timetable.status == 'DRAFT'
            prefix = "Potential conflict" if is_draft else "Teacher is busy"
            
            return True, {
                'type': ConflictType.TEACHER_CONFLICT,
                'severity': severity,
                'message': f"{prefix} with {cell.timetable.batch.code} ({cell.timetable.status}) at {day}-P{period}",
                'details': {
                    'teacher_id': teacher_id,
                    'conflicting_batch': cell.timetable.batch.code if cell.timetable.batch else 'Unknown',
                    'conflicting_subject': cell.subject.name if cell.subject else cell.subject_name or 'Unknown',
                    'conflicting_timetable_id': cell.timetable_id,
                    'status': cell.timetable.status
                }
            }
        
        return False, None
    
    def check_room_conflict(
        self, 
        room_id: int, 
        day: str, 
        period: int,
        exclude_cell_id: int = None
    ) -> Tuple[bool, Optional[Dict]]:
        """
        Check if a room is already occupied at this time slot.
        
        Args:
            room_id: ID of the room
            day: Day of week
            period: Period number
            exclude_cell_id: Cell ID to exclude from check
            
        Returns:
            Tuple of (has_conflict: bool, conflict_details: dict or None)
        """
        conflicting_cells = TimetableCell.objects.filter(
            room_id=room_id,
            day=day,
            period=period,
            is_break=False,
            timetable__status__in=['APPROVED', 'ACTIVE', 'DRAFT']
        ).select_related('timetable', 'timetable__batch')
        
        if self.timetable_id:
            conflicting_cells = conflicting_cells.exclude(timetable_id=self.timetable_id)
            
            # Also exclude OTHER timetables for the SAME batch (mutually exclusive options)
            if self.timetable and self.timetable.batch_id:
                conflicting_cells = conflicting_cells.exclude(timetable__batch_id=self.timetable.batch_id)
        
        if exclude_cell_id:
            conflicting_cells = conflicting_cells.exclude(id=exclude_cell_id)
        
        if conflicting_cells.exists():
            cell = conflicting_cells.first()
            
            # Use WARNING severity for ALL conflicts to allow override (User Request)
            severity = ConflictSeverity.WARNING
            is_draft = cell.timetable.status == 'DRAFT'
            prefix = "Potential conflict" if is_draft else "Room is occupied"
            
            return True, {
                'type': ConflictType.ROOM_CONFLICT,
                'severity': severity,
                'message': f"{prefix} by {cell.timetable.batch.code} ({cell.timetable.status}) at {day}-P{period}",
                'details': {
                    'room_id': room_id,
                    'conflicting_batch': cell.timetable.batch.code if cell.timetable.batch else 'Unknown',
                    'conflicting_timetable_id': cell.timetable_id,
                    'status': cell.timetable.status
                }
            }
        
        return False, None
    
    def check_workload_constraints(
        self, 
        teacher_id: int, 
        day: str = None
    ) -> List[Dict]:
        """
        Check if adding this class would exceed teacher's workload limits.
        
        Args:
            teacher_id: ID of the teacher
            day: Optional day to check daily load
            
        Returns:
            List of warning dictionaries
        """
        warnings = []
        
        try:
            teacher = Faculty.objects.get(id=teacher_id)
            constraints = FacultyWorkloadConstraints.objects.filter(faculty=teacher).first()
            
            # Count current weekly load
            weekly_cells = TimetableCell.objects.filter(
                faculty_id=teacher_id,
                is_break=False,
                timetable__status__in=['APPROVED', 'ACTIVE', 'DRAFT']
            )
            
            if self.timetable and self.timetable.semester:
                weekly_cells = weekly_cells.filter(timetable__semester=self.timetable.semester)
            
            current_weekly_load = weekly_cells.count()
            
            # Check weekly limit
            if constraints and current_weekly_load >= constraints.max_hours_per_week:
                warnings.append({
                    'type': ConflictType.WORKLOAD_EXCEEDED,
                    'severity': ConflictSeverity.WARNING,
                    'message': f"{teacher.name} has {current_weekly_load}/{constraints.max_hours_per_week} hours this week",
                    'details': {
                        'teacher_id': teacher_id,
                        'current_load': current_weekly_load,
                        'max_load': constraints.max_hours_per_week
                    }
                })
            
            # Check daily limit if day specified
            if day and constraints:
                daily_cells = weekly_cells.filter(day=day).count()
                max_daily = constraints.max_hours_per_day or 6
                
                if daily_cells >= max_daily:
                    warnings.append({
                        'type': ConflictType.WORKLOAD_EXCEEDED,
                        'severity': ConflictSeverity.WARNING,
                        'message': f"{teacher.name} already has {daily_cells} classes on {day}",
                        'details': {
                            'teacher_id': teacher_id,
                            'day': day,
                            'current_daily_load': daily_cells,
                            'max_daily_load': max_daily
                        }
                    })
        
        except Faculty.DoesNotExist:
            pass
        
        return warnings
    
    def validate_cell_update(
        self,
        cell_id: int = None,
        teacher_id: int = None,
        subject_id: int = None,
        room_id: int = None,
        day: str = None,
        period: int = None
    ) -> Dict:
        """
        Comprehensive validation for a cell update.
        
        Args:
            cell_id: ID of cell being updated (None for new cell)
            teacher_id: New teacher ID
            subject_id: New subject ID
            room_id: New room ID
            day: Day of the cell
            period: Period of the cell
            
        Returns:
            Dictionary with validation results:
            {
                'valid': bool,
                'conflicts': List[dict],
                'warnings': List[dict]
            }
        """
        conflicts = []
        warnings = []
        
        # Check teacher conflict
        if teacher_id and day and period:
            has_conflict, details = self.check_teacher_conflict(
                teacher_id, day, period, exclude_cell_id=cell_id
            )
            if has_conflict:
                if details['severity'] == ConflictSeverity.CRITICAL:
                    conflicts.append(details)
                else:
                    warnings.append(details)
            
            # Check workload
            workload_warnings = self.check_workload_constraints(teacher_id, day)
            warnings.extend(workload_warnings)
        
        # Check room conflict
        if room_id and day and period:
            has_conflict, details = self.check_room_conflict(
                room_id, day, period, exclude_cell_id=cell_id
            )
            if has_conflict:
                if details['severity'] == ConflictSeverity.CRITICAL:
                    conflicts.append(details)
                else:
                    warnings.append(details)
        
        return {
            'valid': len(conflicts) == 0,
            'conflicts': conflicts,
            'warnings': warnings
        }
