from .models import Conflict
from timetables.models import Timetable, TimetableCell


class ConflictDetector:
    """Service for detecting timetable conflicts"""
    
    def detect_and_create_conflicts(self, timetable_id: int):
        """Detect all conflicts in a timetable and create Conflict records"""
        timetable = Timetable.objects.get(id=timetable_id)
        cells = TimetableCell.objects.filter(timetable=timetable)
        
        conflicts = []
        
        # 1. Check for Room Conflicts (Global)
        # Check against ALL active timetables, including the current one (internal conflicts)
        for cell in cells:
            if not cell.room_id or not cell.day or not cell.period:
                continue
            
            # Find overlapping cells in any active timetable
            overlapping_cells = TimetableCell.objects.filter(
                timetable__is_active=True,
                room_id=cell.room_id,
                day=cell.day,
                period=cell.period
            ).exclude(id=cell.id)  # Exclude self
            
            for other in overlapping_cells:
                other_batch = other.timetable.batch.code
                description = f"Room conflict: Room {cell.room.code} is already booked by {other_batch} at {cell.day} Period {cell.period}"
                
                conflicts.append(Conflict(
                    timetable=timetable,
                    conflict_type='room_overlap',
                    description=description,
                    suggested_solution="Move one class to a different period or room",
                    day=cell.day,
                    period=cell.period
                ))
        
        # 2. Check for Faculty Conflicts (Global)
        for cell in cells:
            if not cell.faculty_id or not cell.day or not cell.period:
                continue
            
            # Find overlapping cells in any active timetable
            overlapping_cells = TimetableCell.objects.filter(
                timetable__is_active=True,
                faculty_id=cell.faculty_id,
                day=cell.day,
                period=cell.period
            ).exclude(id=cell.id)  # Exclude self
            
            for other in overlapping_cells:
                other_batch = other.timetable.batch.code
                faculty_name = cell.faculty.name
                description = f"Faculty conflict: {faculty_name} is already assigned to {other_batch} at {cell.day} Period {cell.period}"
                
                conflicts.append(Conflict(
                    timetable=timetable,
                    conflict_type='faculty_double_booking',
                    description=description,
                    suggested_solution="Assign different faculty or move to different period",
                    day=cell.day,
                    period=cell.period
                ))
        
        # Bulk create conflicts
        if conflicts:
            Conflict.objects.bulk_create(conflicts)
        
        return conflicts

