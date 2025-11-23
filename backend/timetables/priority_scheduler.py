"""
Priority Queue Scheduler for Timetable Generation
Implements 3-tier priority system:
- Priority 1 (Highest): Special classes
- Priority 2: Lab scheduling with consecutive slot constraints  
- Priority 3: Normal classes with greedy + backtracking
"""

import heapq
from typing import List, Dict, Tuple, Optional, Set
from dataclasses import dataclass, field
from collections import defaultdict


@dataclass(order=True)
class SchedulingTask:
    """Represents a scheduling task with priority"""
    priority: int
    task_id: str = field(compare=False)
    subject_id: int = field(compare=False)
    subject_name: str = field(compare=False)
    hours_needed: int = field(compare=False)
    is_lab: bool = field(compare=False)
    requires_consecutive: bool = field(compare=False)
    consecutive_slots_needed: int = field(compare=False, default=1)
    metadata: Dict = field(compare=False, default_factory=dict)


class PriorityScheduler:
    """Priority queue based scheduler for timetable generation"""
    
    # Priority levels
    PRIORITY_SPECIAL = 1  # Highest
    PRIORITY_LAB = 2
    PRIORITY_NORMAL = 3   # Lowest
    
    def __init__(self, config: Dict):
        self.config = config
        self.priority_queue: List[SchedulingTask] = []
        self.blocked_cells: Set[Tuple] = set()  # (day, period, resource_type, resource_id)
        self.scheduled_tasks: List[Dict] = []
        
    def add_special_class(self, subject_id: int, subject_name: str, hours: int, metadata: Dict = None):
        """Add a special class with highest priority"""
        task = SchedulingTask(
            priority=self.PRIORITY_SPECIAL,
            task_id=f"special_{subject_id}",
            subject_id=subject_id,
            subject_name=subject_name,
            hours_needed=hours,
            is_lab=False,
            requires_consecutive=False,
            metadata=metadata or {}
        )
        heapq.heappush(self.priority_queue, task)
        
    def add_lab_session(self, subject_id: int, subject_name: str, 
                       hours: int, consecutive_slots: int = 2, metadata: Dict = None):
        """Add a lab session with Priority 2, requires consecutive slots"""
        task = SchedulingTask(
            priority=self.PRIORITY_LAB,
            task_id=f"lab_{subject_id}",
            subject_id=subject_id,
            subject_name=subject_name,
            hours_needed=hours,
            is_lab=True,
            requires_consecutive=True,
            consecutive_slots_needed=consecutive_slots,
            metadata=metadata or {}
        )
        heapq.heappush(self.priority_queue, task)
        
    def add_normal_class(self, subject_id: int, subject_name: str, hours: int, metadata: Dict = None):
        """Add a normal class with lowest priority"""
        task = SchedulingTask(
            priority=self.PRIORITY_NORMAL,
            task_id=f"normal_{subject_id}",
            subject_id=subject_id,
            subject_name=subject_name,
            hours_needed=hours,
            is_lab=False,
            requires_consecutive=False,
            metadata=metadata or {}
        )
        heapq.heappush(self.priority_queue, task)
        
    def find_consecutive_slots(self, num_slots: int, available_slots: List[Tuple[str, int]]) -> Optional[List[Tuple[str, int]]]:
        """
        Find consecutive time slots for lab sessions
        Ensures break doesn't fall between consecutive periods
        """
        # Get break configuration
        fixed_breaks = self.config.get('fixed_breaks', [])
        break_periods = set()
        for brk in fixed_breaks:
            if isinstance(brk, dict) and 'period' in brk:
                break_periods.add(brk['period'])
        
        # Group slots by day
        slots_by_day = defaultdict(list)
        for day, period in available_slots:
            slots_by_day[day].append(period)
        
        # Sort periods for each day
        for day in slots_by_day:
            slots_by_day[day].sort()
        
        # Find consecutive slots on same day
        for day, periods in slots_by_day.items():
            for i in range(len(periods) - num_slots + 1):
                # Check if next num_slots periods are consecutive
                consecutive = True
                slots = []
                
                for j in range(num_slots):
                    current_period = periods[i + j]
                    
                    # Check if it's consecutive with previous
                    if j > 0 and current_period != periods[i + j - 1] + 1:
                        consecutive = False
                        break
                    
                    # Check if break falls in this range (except at the end)
                    if j < num_slots - 1 and (current_period + 1) in break_periods:
                        consecutive = False
                        break
                    
                    slots.append((day, current_period))
                
                if consecutive and len(slots) == num_slots:
                    return slots
        
        return None
    
    def block_cells(self, assignments: List[Dict]):
        """Block cells in all relevant tables (batch, teacher, lab)"""
        for assignment in assignments:
            day = assignment['day']
            period = assignment['period']
            
            # Block in batch table
            batch_id = assignment.get('batch_id')
            if batch_id:
                self.blocked_cells.add(('day', period, 'batch', batch_id))
            
            # Block in teacher table
            teacher_id = assignment.get('teacher_id')
            if teacher_id:
                self.blocked_cells.add((day, period, 'teacher', teacher_id))
            
            # Block in lab table if applicable
            room_id = assignment.get('room_id')
            is_lab = assignment.get('is_lab', False)
            if room_id and is_lab:
                self.blocked_cells.add((day, period, 'lab', room_id))
    
    def is_slot_available(self, day: str, period: int, 
                         batch_id: int = None, 
                         teacher_id: int = None, 
                         room_id: int = None,
                         is_lab: bool = False) -> bool:
        """Check if a slot is available across all relevant tables"""
        # Check batch availability
        if batch_id and (day, period, 'batch', batch_id) in self.blocked_cells:
            return False
        
        # Check teacher availability
        if teacher_id and (day, period, 'teacher', teacher_id) in self.blocked_cells:
            return False
        
        # Check lab availability
        if is_lab and room_id and (day, period, 'lab', room_id) in self.blocked_cells:
            return False
        
        return True
    
    def get_available_slots(self, all_slots: List[Tuple[str, int]], 
                           batch_id: int = None,
                           teacher_id: int = None,
                           room_id: int = None,
                           is_lab: bool = False) -> List[Tuple[str, int]]:
        """Get list of available slots for given constraints"""
        available = []
        for day, period in all_slots:
            if self.is_slot_available(day, period, batch_id, teacher_id, room_id, is_lab):
                available.append((day, period))
        return available
    
    def schedule(self) -> Tuple[List[Dict], List[str]]:
        """
        Process priority queue and schedule all tasks
        Returns: (scheduled_assignments, unscheduled_tasks)
        """
        assignments = []
        unscheduled = []
        
        while self.priority_queue:
            task = heapq.heappop(self.priority_queue)
            
            print(f"\n📌 Scheduling {task.task_id} (Priority {task.priority})")
            print(f"   Subject: {task.subject_name}, Hours: {task.hours_needed}")
            
            # This is a placeholder - actual slot finding logic will be implemented
            # in the integrated generator that has access to faculty, rooms, etc.
            # For now, just track it
            self.scheduled_tasks.append({
                'task': task,
                'scheduled': False,
                'reason': 'awaiting_integration'
            })
        
        return assignments, unscheduled
    
    def get_scheduling_summary(self) -> Dict:
        """Get summary of scheduling results"""
        total = len(self.scheduled_tasks)
        scheduled = sum(1 for t in self.scheduled_tasks if t['scheduled'])
        
        by_priority = defaultdict(lambda: {'total': 0, 'scheduled': 0})
        for task_info in self.scheduled_tasks:
            task = task_info['task']
            priority_name = {
                self.PRIORITY_SPECIAL: 'Special Classes',
                self.PRIORITY_LAB: 'Lab Sessions',
                self.PRIORITY_NORMAL: 'Normal Classes'
            }.get(task.priority, 'Unknown')
            
            by_priority[priority_name]['total'] += 1
            if task_info['scheduled']:
                by_priority[priority_name]['scheduled'] += 1
        
        return {
            'total_tasks': total,
            'scheduled': scheduled,
            'unscheduled': total - scheduled,
            'by_priority': dict(by_priority),
            'blocked_cells_count': len(self.blocked_cells)
        }
