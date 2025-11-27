"""
Layer 1: Hard Constraints (MUST NEVER BE VIOLATED)
These constraints are absolute requirements that cannot be broken
"""
from typing import Dict, Any
from .base import Constraint


class TeacherAvailabilityConstraint(Constraint):
    """Teacher cannot teach multiple classes at the same time"""
    
    def __init__(self):
        super().__init__(
            constraint_id="L1_TEACHER_AVAILABILITY",
            name="Teacher Availability",
            description="A teacher can only teach one class at a time",
            weight=100.0,
            is_hard=True
        )
    
    def check(self, context: Dict[str, Any]) -> bool:
        """Check if teacher is available at this slot"""
        teacher = context.get('teacher')
        day = context.get('day')
        period = context.get('period')
        teacher_grid = context.get('teacher_grid')
        
        if not all([teacher, day, period, teacher_grid]):
            return False
        
        # Check if teacher is already occupied at this slot
        return not teacher_grid.is_occupied(day, period)
    
    def get_violation_penalty(self, context: Dict[str, Any]) -> float:
        return float('inf')  # Hard constraint - infinite penalty


class RoomAvailabilityConstraint(Constraint):
    """Room can only be used by one class at a time"""
    
    def __init__(self):
        super().__init__(
            constraint_id="L1_ROOM_AVAILABILITY",
            name="Room Availability",
            description="A room can only host one class at a time",
            weight=100.0,
            is_hard=True
        )
    
    def check(self, context: Dict[str, Any]) -> bool:
        room = context.get('room')
        day = context.get('day')
        period = context.get('period')
        room_grid = context.get('room_grid')
        
        if not all([room, day, period, room_grid]):
            return False
        
        return not room_grid.is_occupied(day, period)
    
    def get_violation_penalty(self, context: Dict[str, Any]) -> float:
        return float('inf')


class RoomTypeMatchConstraint(Constraint):
    """Subject must be assigned to correct room type (lab/lecture)"""
    
    def __init__(self):
        super().__init__(
            constraint_id="L1_ROOM_TYPE_MATCH",
            name="Room Type Match",
            description="Subjects must be in appropriate room types",
            weight=100.0,
            is_hard=True
        )
    
    def check(self, context: Dict[str, Any]) -> bool:
        subject = context.get('subject')
        room = context.get('room')
        
        if not all([subject, room]):
            return False
        
        # Lab subjects need lab rooms
        if subject.is_lab:
            return room.room_type == 'Lab'
        
        # Regular subjects can use lecture halls or classrooms
        return room.room_type in ['Lecture', 'Classroom']
    
    def get_violation_penalty(self, context: Dict[str, Any]) -> float:
        return float('inf')


class MaxPeriodsPerDayConstraint(Constraint):
    """Teacher cannot exceed maximum periods per day"""
    
    def __init__(self):
        super().__init__(
            constraint_id="L1_MAX_PERIODS_PER_DAY",
            name="Max Periods Per Day",
            description="Teacher workload limit per day",
            weight=100.0,
            is_hard=True
        )
    
    def check(self, context: Dict[str, Any]) -> bool:
        teacher = context.get('teacher')
        day = context.get('day')
        current_assignments = context.get('current_assignments', [])
        
        if not all([teacher, day]):
            return True  # No teacher specified, constraint doesn't apply
        
        # Count periods already assigned to teacher on this day
        periods_today = sum(
            1 for assignment in current_assignments
            if assignment.get('teacher') == teacher and assignment.get('day') == day
        )
        
        # Get teacher's max limit (default 6 if not set)
        max_periods = getattr(teacher, 'max_periods_per_day', 6)
        
        return periods_today < max_periods
    
    def get_violation_penalty(self, context: Dict[str, Any]) -> float:
        return float('inf')


class MandatoryGapBetweenLabsConstraint(Constraint):
    """Labs must have mandatory gap between sessions"""
    
    def __init__(self, min_gap_periods: int = 1):
        super().__init__(
            constraint_id="L1_LAB_GAP",
            name="Mandatory Lab Gap",
            description=f"Minimum {min_gap_periods} period gap between lab sessions",
            weight=100.0,
            is_hard=True
        )
        self.min_gap_periods = min_gap_periods
    
    def check(self, context: Dict[str, Any]) -> bool:
        subject = context.get('subject')
        day = context.get('day')
        period = context.get('period')
        batch_id = context.get('batch_id')
        current_assignments = context.get('current_assignments', [])
        
        if not subject or not subject.is_lab:
            return True  # Not a lab, constraint doesn't apply
        
        # Find other lab sessions for same subject on same day
        lab_sessions = [
            a for a in current_assignments
            if (a.get('subject') == subject and 
                a.get('day') == day and 
                a.get('batch_id') == batch_id and
                a.get('subject').is_lab)
        ]
        
        # Check minimum gap
        for session in lab_sessions:
            session_period = session.get('period')
            if abs(session_period - period) <= self.min_gap_periods:
                return False  # Too close!
        
        return True
    
    def get_violation_penalty(self, context: Dict[str, Any]) -> float:
        return float('inf')


class NoDuplicateCoreSubjectsConstraint(Constraint):
    """No two core subjects of same semester in same slot"""
    
    def __init__(self):
        super().__init__(
            constraint_id="L1_NO_DUPLICATE_CORE",
            name="No Duplicate Core Subjects",
            description="Core subjects cannot overlap within same semester",
            weight=100.0,
            is_hard=True
        )
    
    def check(self, context: Dict[str, Any]) -> bool:
        subject = context.get('subject')
        day = context.get('day')
        period = context.get('period')
        semester = context.get('semester')
        department = context.get('department')
        current_assignments = context.get('current_assignments', [])
        
        if not subject or getattr(subject, 'is_elective', False):
            return True  # Elective, doesn't apply
        
        # Check if another core subject from same semester/dept is scheduled
        for assignment in current_assignments:
            other_subject = assignment.get('subject')
            if (other_subject and 
                not getattr(other_subject, 'is_elective', False) and
                other_subject != subject and
                assignment.get('day') == day and
                assignment.get('period') == period and
                assignment.get('semester') == semester and
                assignment.get('department') == department):
                return False  # Conflict!
        
        return True
    
    def get_violation_penalty(self, context: Dict[str, Any]) -> float:
        return float('inf')


class HardConstraintValidator:
    """Validator for all L1 hard constraints"""
    
    def __init__(self):
        self.constraints = [
            TeacherAvailabilityConstraint(),
            RoomAvailabilityConstraint(),
            RoomTypeMatchConstraint(),
            MaxPeriodsPerDayConstraint(),
            MandatoryGapBetweenLabsConstraint(),
            NoDuplicateCoreSubjectsConstraint(),
        ]
    
    def validate(self, context: Dict[str, Any]) -> tuple[bool, list]:
        """
        Validate all hard constraints
        
        Returns:
            tuple: (all_valid, violations)
        """
        violations = []
        
        for constraint in self.constraints:
            if not constraint.check(context):
                violation = constraint.get_violation_details(context)
                if violation:
                    violations.append(violation)
        
        return len(violations) == 0, violations
    
    def get_all_constraints(self):
        """Get list of all hard constraints"""
        return self.constraints
