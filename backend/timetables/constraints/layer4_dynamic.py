"""
Layer 4: Dynamic Constraints (Real-time handling)
"""
from typing import Dict, Any, List
from datetime import datetime
from .base import Constraint


class TeacherLeaveConstraint(Constraint):
    """Handle teacher leave dynamically"""
    
    def __init__(self, leave_records: List[Dict] = None):
        super().__init__(
            constraint_id="L4_TEACHER_LEAVE",
            name="Teacher Leave",
            description="Prevent scheduling when teacher is on leave",
            weight=100.0,
            is_hard=True
        )
        self.leave_records = leave_records or []
    
    def check(self, context: Dict[str, Any]) -> bool:
        """Check if teacher is available (not on leave)"""
        teacher = context.get('teacher')
        day = context.get('day')
        date = context.get('date')  # Actual date if available
        
        if not teacher:
            return True
        
        # Check against leave records
        for leave in self.leave_records:
            if (leave.get('teacher_id') == teacher.id and
                leave.get('day') == day):
                return False  # Teacher on leave
        
        return True
    
    def get_violation_penalty(self, context: Dict[str, Any]) -> float:
        return float('inf')  # Hard constraint


class RoomUnavailabilityConstraint(Constraint):
    """Handle room unavailability dynamically"""
    
    def __init__(self, unavailable_rooms: List[Dict] = None):
        super().__init__(
            constraint_id="L4_ROOM_UNAVAILABLE",
            name="Room Unavailability",
            description="Prevent scheduling in unavailable rooms",
            weight=100.0,
            is_hard=True
        )
        self.unavailable_rooms = unavailable_rooms or []
    
    def check(self, context: Dict[str, Any]) -> bool:
        """Check if room is available"""
        room = context.get('room')
        day = context.get('day')
        period = context.get('period')
        
        if not room:
            return True
        
        # Check against unavailability records
        for unavailable in self.unavailable_rooms:
            if (unavailable.get('room_id') == room.id and
                unavailable.get('day') == day and
                unavailable.get('period') == period):
                return False  # Room unavailable
        
        return True
    
    def get_violation_penalty(self, context: Dict[str, Any]) -> float:
        return float('inf')  # Hard constraint


class DynamicConstraintHandler:
    """Handler for L4 dynamic constraints"""
    
    def __init__(self):
        self.constraints = []
        self.leave_records = []
        self.room_unavailability = []
    
    def add_teacher_leave(self, teacher_id: int, day: str, periods: List[int] = None):
        """Add teacher leave record"""
        self.leave_records.append({
            'teacher_id': teacher_id,
            'day': day,
            'periods': periods or []  # All periods if not specified
        })
        
        # Update constraint
        self.constraints = [
            TeacherLeaveConstraint(self.leave_records),
            RoomUnavailabilityConstraint(self.room_unavailability),
        ]
    
    def add_room_unavailability(self, room_id: int, day: str, period: int):
        """Add room unavailability record"""
        self.room_unavailability.append({
            'room_id': room_id,
            'day': day,
            'period': period
        })
        
        # Update constraints
        self.constraints = [
            TeacherLeaveConstraint(self.leave_records),
            RoomUnavailabilityConstraint(self.room_unavailability),
        ]
    
    def get_all_constraints(self):
        """Get list of all dynamic constraints"""
        return self.constraints
    
    def clear_dynamic_constraints(self):
        """Clear all dynamic constraints"""
        self.leave_records = []
        self.room_unavailability = []
        self.constraints = []
