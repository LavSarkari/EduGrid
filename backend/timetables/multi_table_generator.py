"""
Multi-Table Generator for Timetables
Generates separate timetable views for batches, teachers, and labs simultaneously
with synchronized cell blocking across all tables.
"""

from typing import Dict, List, Tuple, Set, Optional
from dataclasses import dataclass, field
from collections import defaultdict
from django.db import transaction

from batches.models import Batch
from faculty.models import Faculty
from rooms.models import Room
from subjects.models import Subject
from .models import Timetable, TimetableCell
from .priority_scheduler import PriorityScheduler


@dataclass
class TableView:
    """Represents a timetable view for a specific entity"""
    entity_type: str  # 'batch', 'teacher', or 'lab'
    entity_id: int
    entity_name: str
    grid: Dict[Tuple[str, int], Dict] = field(default_factory=dict)  # (day, period) -> cell_data
    blocked_slots: Set[Tuple[str, int]] = field(default_factory=set)
    
    def block_slot(self, day: str, period: int):
        """Mark a slot as blocked"""
        self.blocked_slots.add((day, period))
    
    def is_slot_available(self, day: str, period: int) -> bool:
        """Check if a slot is available"""
        return (day, period) not in self.blocked_slots
    
    def assign_slot(self, day: str, period: int, cell_data: Dict):
        """Assign data to a slot"""
        self.grid[(day, period)] = cell_data
        self.block_slot(day, period)


class MultiTableGenerator:
    """
    Generates multiple timetable views simultaneously:
    - Batch-wise tables (student perspective)
    - Teacher-wise tables (faculty perspective)  
    - Lab-wise tables (lab room perspective)
    
    Total tables = num_batches + num_teachers + num_labs
    """
    
    def __init__(self, batches: List[Batch], teachers: List[Faculty], 
                 labs: List[Room], config: Dict):
        self.config = config
        self.batches = batches
        self.teachers = teachers
        self.labs = labs
        
        # Create table views for each entity
        self.batch_tables: Dict[int, TableView] = {}
        self.teacher_tables: Dict[int, TableView] = {}
        self.lab_tables: Dict[int, TableView] = {}
        
        # Global blocking registry
        self.global_blocked_cells: Set[Tuple] = set()  # (day, period, resource_type, resource_id)
        
        # Assignment tracking
        self.all_assignments: List[Dict] = []
        
        self._initialize_tables()
    
    def _initialize_tables(self):
        """Initialize table views for all entities"""
        # Batch tables
        for batch in self.batches:
            self.batch_tables[batch.id] = TableView(
                entity_type='batch',
                entity_id=batch.id,
                entity_name=f"{batch.code} - {batch.program} Year {batch.year}"
            )
        
        # Teacher tables
        for teacher in self.teachers:
            self.teacher_tables[teacher.id] = TableView(
                entity_type='teacher',
                entity_id=teacher.id,
                entity_name=teacher.name
            )
        
        # Lab tables
        for lab in self.labs:
            if lab.room_type == 'Lab':
                self.lab_tables[lab.id] = TableView(
                    entity_type='lab',
                    entity_id=lab.id,
                    entity_name=lab.code
                )
    
    def assign_class(self, assignment: Dict) -> bool:
        """
        Assign a class to all relevant tables simultaneously
        
        Args:
            assignment: Dict with keys:
                - day, period, batch_id, teacher_id, room_id, subject_id
                - subject_name, is_lab
        
        Returns:
            bool: True if assignment successful, False otherwise
        """
        day = assignment['day']
        period = assignment['period']
        batch_id = assignment['batch_id']
        teacher_id = assignment['teacher_id']
        room_id = assignment['room_id']
        subject_id = assignment['subject_id']
        subject_name = assignment.get('subject_name', 'Unknown')
        is_lab = assignment.get('is_lab', False)
        
        # Check if all slots are available
        if not self._check_slot_availability(day, period, batch_id, teacher_id, room_id, is_lab):
            return False
        
        # Create cell data
        cell_data = {
            'subject_id': subject_id,
            'subject_name': subject_name,
            'teacher_id': teacher_id,
            'teacher_name': assignment.get('teacher_name', ''),
            'room_id': room_id,
            'room_code': assignment.get('room_code', ''),
            'batch_id': batch_id,
            'batch_code': assignment.get('batch_code', ''),
            'is_lab': is_lab
        }
        
        # Assign to batch table
        if batch_id in self.batch_tables:
            self.batch_tables[batch_id].assign_slot(day, period, {
                'subject': subject_name,
                'teacher': assignment.get('teacher_name', ''),
                'room': assignment.get('room_code', '')
            })
        
        # Assign to teacher table
        if teacher_id in self.teacher_tables:
            self.teacher_tables[teacher_id].assign_slot(day, period, {
                'subject': subject_name,
                'batch': assignment.get('batch_code', ''),
                'room': assignment.get('room_code', '')
            })
        
        # Assign to lab table if applicable
        if is_lab and room_id in self.lab_tables:
            self.lab_tables[room_id].assign_slot(day, period, {
                'subject': subject_name,
                'batch': assignment.get('batch_code', ''),
                'teacher': assignment.get('teacher_name', '')
            })
        
        # Add to global blocked cells
        self.global_blocked_cells.add((day, period, 'batch', batch_id))
        self.global_blocked_cells.add((day, period, 'teacher', teacher_id))
        if is_lab:
            self.global_blocked_cells.add((day, period, 'lab', room_id))
        
        # Track assignment
        self.all_assignments.append(assignment)
        
        return True
    
    def _check_slot_availability(self, day: str, period: int, 
                                 batch_id: int, teacher_id: int, 
                                 room_id: int, is_lab: bool) -> bool:
        """Check if a slot is available across all relevant tables"""
        # Check batch availability
        if batch_id in self.batch_tables:
            if not self.batch_tables[batch_id].is_slot_available(day, period):
                return False
        
        # Check teacher availability
        if teacher_id in self.teacher_tables:
            if not self.teacher_tables[teacher_id].is_slot_available(day, period):
                return False
        
        # Check lab availability
        if is_lab and room_id in self.lab_tables:
            if not self.lab_tables[room_id].is_slot_available(day, period):
                return False
        
        return True
    
    def get_batch_table(self, batch_id: int) -> Optional[TableView]:
        """Get timetable for a specific batch"""
        return self.batch_tables.get(batch_id)
    
    def get_teacher_table(self, teacher_id: int) -> Optional[TableView]:
        """Get timetable for a specific teacher"""
        return self.teacher_tables.get(teacher_id)
    
    def get_lab_table(self, lab_id: int) -> Optional[TableView]:
        """Get timetable for a specific lab"""
        return self.lab_tables.get(lab_id)
    
    def save_to_database(self, owner) -> Dict[str, List[Timetable]]:
        """
        Save all table views to database
        
        Returns:
            Dict with keys 'batch_timetables', 'teacher_timetables', 'lab_timetables'
        """
        saved_timetables = {
            'batch_timetables': [],
            'teacher_timetables': [],
            'lab_timetables': []
        }
        
        with transaction.atomic():
            # Save batch timetables
            for batch_id, table_view in self.batch_tables.items():
                batch = Batch.objects.get(id=batch_id)
                timetable = Timetable.objects.create(
                    batch=batch,
                    week='Current',
                    semester=self.config.get('semester', 1),
                    title=f"{batch.code} - Timetable",
                    config=self.config,
                    owner=owner,
                    status='DRAFT'
                )
                
                # Create cells
                for (day, period), cell_data in table_view.grid.items():
                    TimetableCell.objects.create(
                        timetable=timetable,
                        day=day,
                        period=period,
                        subject_name=cell_data.get('subject', ''),
                        faculty_name=cell_data.get('teacher', ''),
                        room_code=cell_data.get('room', ''),
                        table_type='BATCH',
                        table_ref_id=batch_id
                    )
                
                saved_timetables['batch_timetables'].append(timetable)
            
            # Save teacher timetables
            for teacher_id, table_view in self.teacher_tables.items():
                teacher = Faculty.objects.get(id=teacher_id)
                timetable = Timetable.objects.create(
                    batch=None,  # Teacher tables don't have a batch
                    week='Current',
                    semester=self.config.get('semester', 1),
                    title=f"{teacher.name} - Schedule",
                    config=self.config,
                    owner=owner,
                    status='DRAFT'
                )
                
                # Create cells
                for (day, period), cell_data in table_view.grid.items():
                    TimetableCell.objects.create(
                        timetable=timetable,
                        day=day,
                        period=period,
                        subject_name=cell_data.get('subject', ''),
                        faculty_name='',  # Not needed in teacher view
                        room_code=cell_data.get('room', ''),
                        table_type='TEACHER',
                        table_ref_id=teacher_id
                    )
                
                saved_timetables['teacher_timetables'].append(timetable)
            
            # Save lab timetables
            for lab_id, table_view in self.lab_tables.items():
                lab = Room.objects.get(id=lab_id)
                timetable = Timetable.objects.create(
                    batch=None,
                    week='Current',
                    semester=self.config.get('semester', 1),
                    title=f"{lab.code} - Lab Schedule",
                    config=self.config,
                    owner=owner,
                    status='DRAFT'
                )
                
                # Create cells
                for (day, period), cell_data in table_view.grid.items():
                    TimetableCell.objects.create(
                        timetable=timetable,
                        day=day,
                        period=period,
                        subject_name=cell_data.get('subject', ''),
                        faculty_name=cell_data.get('teacher', ''),
                        room_code='',  # Not needed in lab view
                        table_type='LAB',
                        table_ref_id=lab_id
                    )
                
                saved_timetables['lab_timetables'].append(timetable)
        
        return saved_timetables
    
    def get_generation_summary(self) -> Dict:
        """Get summary of table generation"""
        return {
            'total_tables': len(self.batch_tables) + len(self.teacher_tables) + len(self.lab_tables),
            'batch_tables': len(self.batch_tables),
            'teacher_tables': len(self.teacher_tables),
            'lab_tables': len(self.lab_tables),
            'total_assignments': len(self.all_assignments),
            'blocked_cells': len(self.global_blocked_cells)
        }
    
    def get_table_utilization(self) -> Dict:
        """Get utilization statistics for all tables"""
        utilization = {
            'batches': {},
            'teachers': {},
            'labs': {}
        }
        
        # Calculate total possible slots  
        working_days = self.config.get('working_days', ['Mon', 'Tue', 'Wed', 'Thu', 'Fri'])
        periods_per_day = self.config.get('periods_per_day', 7)
        total_slots = len(working_days) * periods_per_day
        
        # Batch utilization
        for batch_id, table in self.batch_tables.items():
            filled_slots = len(table.grid)
            utilization['batches'][batch_id] = {
                'entity_name': table.entity_name,
                'filled_slots': filled_slots,
                'total_slots': total_slots,
                'utilization_percent': (filled_slots / total_slots * 100) if total_slots > 0 else 0
            }
        
        # Teacher utilization
        for teacher_id, table in self.teacher_tables.items():
            filled_slots = len(table.grid)
            utilization['teachers'][teacher_id] = {
                'entity_name': table.entity_name,
                'filled_slots': filled_slots,
                'total_slots': total_slots,
                'utilization_percent': (filled_slots / total_slots * 100) if total_slots > 0 else 0
            }
        
        # Lab utilization
        for lab_id, table in self.lab_tables.items():
            filled_slots = len(table.grid)
            utilization['labs'][lab_id] = {
                'entity_name': table.entity_name,
                'filled_slots': filled_slots,
                'total_slots': total_slots,
                'utilization_percent': (filled_slots / total_slots * 100) if total_slots > 0 else 0
            }
        
        return utilization
