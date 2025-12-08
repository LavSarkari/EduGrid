"""
Common utilities for Timetable Generators
"""
from typing import List, Dict, Optional, Tuple
from datetime import datetime

class CellAlreadyOccupiedError(Exception):
    """Raised when trying to assign to an already occupied cell"""
    pass


class ConstraintTracker:
    """Track constraint fulfillment during generation"""
    
    def __init__(self):
        self.fulfilled = []
        self.unfulfilled = []
        
    def mark_fulfilled(self, constraint_type: str, identifier: str):
        """Mark a constraint as successfully fulfilled"""
        self.fulfilled.append({
            'type': constraint_type,
            'id': identifier,
            'timestamp': datetime.now().isoformat()
        })
    
    def mark_unfulfilled(self, constraint_type: str, identifier: str, reason: str):
        """Mark a constraint as unfulfilled with reason"""
        self.unfulfilled.append({
            'type': constraint_type,
            'id': identifier,
            'reason': reason,
            'timestamp': datetime.now().isoformat()
        })
    
    def unfulfilled_percentage(self) -> float:
        """Calculate percentage of unfulfilled constraints"""
        total = len(self.fulfilled) + len(self.unfulfilled)
        if total == 0:
            return 0.0
        return (len(self.unfulfilled) / total) * 100.0
    
    def get_report(self) -> dict:
        """Get comprehensive constraint report"""
        total = len(self.fulfilled) + len(self.unfulfilled)
        return {
            'total_constraints': total,
            'fulfilled': len(self.fulfilled),
            'unfulfilled': len(self.unfulfilled),
            'fulfillment_percentage': 100.0 - self.unfulfilled_percentage() if total > 0 else 0.0,
            'details': {
                'fulfilled_list': self.fulfilled,
                'unfulfilled_list': self.unfulfilled
            }
        }


class TimetableGrid:
    """Represents a single timetable grid (for a batch, teacher, or lab)"""
    
    def __init__(self, entity_id: int, entity_type: str, working_days: List[str], lectures_per_day: int):
        self.entity_id = entity_id
        self.entity_type = entity_type  # 'BATCH', 'TEACHER', 'LAB'
        self.working_days = working_days
        self.lectures_per_day = lectures_per_day
        
        # Grid: dict[(day, lecture_num)] -> assignment
        self.grid = {}
        self._initialize_grid()
    
    def _initialize_grid(self):
        """Initialize all cells as empty"""
        for day in self.working_days:
            for lecture_num in range(1, self.lectures_per_day + 1):
                self.grid[(day, lecture_num)] = None
    
    def is_occupied(self, day: str, lecture_num: int) -> bool:
        """Check if cell is already occupied"""
        return self.grid.get((day, lecture_num)) is not None
    
    def assign(self, day: str, lecture_num: int, assignment: dict):
        """Assign a class to a cell"""
        key = (day, lecture_num)
        if self.grid.get(key) is None:
            self.grid[key] = []
            
        # Parallel Scheduling Update: Allow filling unless specific constraint blocks it
        # For now, we trust the generator's logic on knowing when to allow parallel
        # But we could add checks here if we wanted to prevent mixed types
        
        self.grid[key].append(assignment)
    
    def get_assignment(self, day: str, lecture_num: int) -> Optional[List[dict]]:
        """Get assignment for a cell (Returns list of assignments)"""
        return self.grid.get((day, lecture_num))

    def unassign(self, day: str, lecture_num: int):
        """Clear assignment for a cell (used in backtracking)"""
        self.grid[(day, lecture_num)] = None
