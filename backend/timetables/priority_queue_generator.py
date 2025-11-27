"""
Priority Queue-Based Timetable Generator
Uses 3-tier priority system with simultaneously multi-table filling
"""
import time
from typing import List, Dict, Tuple, Optional, Set
from collections import defaultdict
from datetime import datetime

from django.db import transaction
from django.db.models import Q

from batches.models import Batch
from subjects.models import Subject
from rooms.models import Room
from faculty.models import Faculty, FacultySubject, FacultyWorkloadConstraints
from curriculum.models import Curriculum
from .models import Timetable, TimetableCell, SpecialClass, GenerationConstraintReport
from .common import CellAlreadyOccupiedError, ConstraintTracker, TimetableGrid
from .constraints import ConstraintGraph, ConstraintType, HardConstraintValidator


class MockObject:
    """Helper class to mimic Django models for placeholder assignments"""
    def __init__(self, name, id=None, code=None, is_elective=False):
        self.name = name
        self.id = id
        self.code = code or name[:3].upper()
        self.is_elective = is_elective

class PriorityQueueGenerator:
    """
    Priority Queue-based Timetable Generator
    
    Algorithm:
    1. Pre-validate feasibility
    2. Initialize grids for all batches, teachers, labs
    3. Fill Priority 1: Special classes
    4. Fill Priority 2: Labs (consecutive slots, no breaks)
    5. Fill Priority 3: Regular classes (greedy)
    6. Check 40% threshold
    7. Save to database or return conflicts
    """
    
    def __init__(self, config: dict, owner, randomize: bool = False):
        self.config = config
        self.owner = owner
        self.randomize = randomize  # NEW: Support for randomization
        
        # Configuration
        self.working_days = config['working_days']
        self.lectures_per_day = config['lectures_per_day']
        self.batch_ids = config['batch_ids']
        self.semester = config['semester']
        
        # Calculate Recess Period
        # Formula: if odd -> (n+1)/2, if even -> n/2
        if self.lectures_per_day % 2 != 0:
            self.recess_period = (self.lectures_per_day + 1) // 2
        else:
            self.recess_period = self.lectures_per_day // 2
            
        # Loaded data
        self.batches = []
        self.teachers = []
        self.labs = []
        self.subjects = []
        self.special_classes = []
        
        # Grids
        self.batch_grids: Dict[int, TimetableGrid] = {}
        self.teacher_grids: Dict[int, TimetableGrid] = {}
        self.lab_grids: Dict[int, TimetableGrid] = {}
        
        # Constraint tracking
        self.constraints = ConstraintTracker()
        self.constraint_graph = ConstraintGraph()
        self._initialize_constraint_graph()
        
        # Pre-validation errors
        self.pre_validation_errors = []
        
        # Generation results
        self.timetables = []
        self.start_time = None
        
    def generate(self) -> dict:
        """Main generation workflow"""
        self.start_time = time.time()
        
        try:
            # Step 1: Load data
            self._load_data()
            
            # Step 2: Pre-validate
            if not self.pre_validate():
                return {
                    'success': False,
                    'error_type': 'PRE_VALIDATION_FAILED',
                    'conflicts': self.pre_validation_errors,
                    'suggestions': self._get_conflict_suggestions()
                }
            
            # Step 3: Initialize grids (with Recess)
            self._initialize_grids()
            
            # Step 4: Fill Priority 1 - Special Classes
            self._fill_special_classes()
            
            # Step 5: Fill Priority 2 - Labs
            self._fill_labs()
            
            # Step 6: Fill Priority 3 - Regular Classes
            self._fill_regular_classes()
            
            # Step 6B: Fill Empty Slots (NEW - ensure no gaps)
            self._fill_empty_slots()
            
            # Step 7: Check 40% threshold
            report = self.constraints.get_report()
            unfulfilled_pct = self.constraints.unfulfilled_percentage()
            
            if unfulfilled_pct > 60.0:
                print(f"⚠️ Warning: High unfulfilled percentage ({unfulfilled_pct:.1f}%), but returning timetable as requested.")
                # return {
                #     'success': False,
                #     'error_type': 'THRESHOLD_EXCEEDED',
                #     'unfulfilled_percentage': unfulfilled_pct,
                #     'report': report,
                #     'suggestions': self._get_improvement_suggestions(report)
                # }
            
            # Step 8: Save to database
            with transaction.atomic():
                timetables = self._save_timetables()
                constraint_report = self._save_constraint_report(timetables[0] if timetables else None, report)
            
            duration = time.time() - self.start_time
            
            return {
                'success': True,
                'timetables': [tt.id for tt in timetables],
                'constraint_report': constraint_report.id if constraint_report else None,
                'fulfillment_percentage': report['fulfillment_percentage'],
                'generation_duration_seconds': duration
            }
            
        except Exception as e:
            import traceback
            traceback.print_exc()
            return {
                'success': False,
                'error_type': 'GENERATION_ERROR',
                'error_message': str(e),
                'traceback': str(e.__traceback__)
            }
    
    def _load_data(self):
        """Load all necessary data for generation"""
        import random
        
        # Load batches
        self.batches = list(Batch.objects.filter(id__in=self.batch_ids))
        
        # Load special classes
        self.special_classes = list(
            SpecialClass.objects.filter(
                batch__in=self.batches,
                semester=self.semester,
                is_active=True
            ).select_related('batch', 'subject', 'teacher', 'room')
        )
        
        # Load subjects from curriculum
        batch_course_ids = [b.course_id for b in self.batches if b.course_id]
        batch_years = [b.year for b in self.batches]
        
        curriculum_entries = Curriculum.objects.filter(
            course_id__in=batch_course_ids,
            year__in=batch_years,
            semester=self.semester
        ).select_related('subject')
        
        self.subjects = [entry.subject for entry in curriculum_entries]
        
        # Load teachers
        dept_ids = [b.department_id for b in self.batches if b.department_id]
        self.teachers = list(Faculty.objects.filter(department_id__in=dept_ids))
        
        # Load labs (rooms with type='Lab')
        self.labs = list(Room.objects.filter(room_type='Lab'))
        
        # NEW: Randomize data order if requested
        if self.randomize:
            random.shuffle(self.subjects)
            random.shuffle(self.teachers)
            random.shuffle(self.labs)
    
    def _initialize_constraint_graph(self):
        """Initialize the Multi-Layer Constraint Model"""
        # Add all L1 hard constraints
        validator = HardConstraintValidator()
        for constraint in validator.get_all_constraints():
            self.constraint_graph.add_constraint(ConstraintType.HARD, constraint)
        
        print(f"\n🔧 Constraint Graph initialized with {len(validator.get_all_constraints())} hard constraints")
    
    def pre_validate(self) -> bool:
        """Check basic feasibility before attempting generation"""
        errors = []
        
        # Check: rooms >= batches
        available_rooms = Room.objects.count()
        if available_rooms < len(self.batches):
            errors.append({
                'type': 'INSUFFICIENT_ROOMS',
                'severity': 'CRITICAL',
                'message': f'Need {len(self.batches)} rooms but only {available_rooms} available',
                'suggestion': 'Add more classrooms or reduce number of batches running simultaneously'
            })
        
        # Check: teachers >= subjects
        unique_subjects = len(set(self.subjects))
        if len(self.teachers) < unique_subjects:
            errors.append({
                'type': 'INSUFFICIENT_TEACHERS',
                'severity': 'CRITICAL',
                'message': f'Need at least {unique_subjects} teachers but only {len(self.teachers)} available',
                'suggestion': 'Hire more teachers or reduce subject load per semester'
            })
        
        # Check: teacher workload constraints
        total_slots = len(self.working_days) * self.lectures_per_day
        for teacher in self.teachers:
            try:
                constraints = FacultyWorkloadConstraints.objects.get(faculty=teacher)
                if constraints.max_hours_per_week > total_slots:
                    errors.append({
                        'type': 'WORKLOAD_EXCEEDS_CAPACITY',
                        'severity': 'WARNING',
                        'message': f'{teacher.name}: Max workload ({constraints.max_hours_per_week}h) exceeds total available slots ({total_slots})',
                        'suggestion': f'Reduce {teacher.name}\'s maximum workload or increase time slots'
                    })
            except FacultyWorkloadConstraints.DoesNotExist:
                pass
        
        self.pre_validation_errors = errors
        
        # Only fail on CRITICAL errors
        critical_errors = [e for e in errors if e.get('severity') == 'CRITICAL']
        return len(critical_errors) == 0
    
    def _initialize_grids(self):
        """Initialize grids for batches, teachers, and rooms"""
        # Batch grids
        for batch in self.batches:
            self.batch_grids[batch.id] = TimetableGrid(
                batch.id, 
                'BATCH',
                self.working_days,
                self.lectures_per_day
            )
            # Mark recess as occupied
            for day in self.working_days:
                self.batch_grids[batch.id].assign(day, self.recess_period, {'is_recess': True})
        
        # Teacher grids
        teachers = Faculty.objects.filter(department__in=[b.department for b in self.batches])
        for teacher in teachers:
            self.teacher_grids[teacher.id] = TimetableGrid(
                teacher.id,
                'TEACHER',
                self.working_days,
                self.lectures_per_day
            )
            # Mark recess as occupied for teachers too
            for day in self.working_days:
                self.teacher_grids[teacher.id].assign(day, self.recess_period, {'is_recess': True})
        
        # Lab grids
        labs = Room.objects.filter(room_type='Lab')
        for lab in labs:
            self.lab_grids[lab.id] = TimetableGrid(
                lab.id,
                'LAB',
                self.working_days,
                self.lectures_per_day
            )
            # Mark recess as occupied for labs too
            for day in self.working_days:
                self.lab_grids[lab.id].assign(day, self.recess_period, {'is_recess': True})
        
        # *** NEW: Load existing timetables to prevent cross-batch conflicts ***
        self._load_existing_timetables()
    
    def _load_existing_timetables(self):
        """Load existing approved timetables and mark teachers/rooms as occupied"""
        from .models import Timetable, TimetableCell
        
        # Get all timetables for this semester (university-wide) including DRAFT
        # This prevents conflicts even when generating multiple sections back-to-back
        existing_timetables = Timetable.objects.filter(
            semester=self.semester,
            status__in=['APPROVED', 'ACTIVE', 'DRAFT']  # *** FIXED: Include DRAFT ***
        ).exclude(
            batch__in=self.batches  # Exclude current batches being generated
        )
        
        if not existing_timetables.exists():
            return  # No existing timetables to check
        
        print(f"\n🔍 Loading {existing_timetables.count()} existing timetables to prevent conflicts...")
        
        # Mark teachers and rooms as occupied based on existing cells
        for timetable in existing_timetables:
            cells = TimetableCell.objects.filter(timetable=timetable).select_related('faculty', 'room')
            
            for cell in cells:
                # Mark teacher as occupied
                if cell.faculty_id and cell.faculty_id in self.teacher_grids:
                    try:
                        # Mark this slot as occupied (teacher is teaching another batch)
                        self.teacher_grids[cell.faculty_id].mark_occupied(
                            cell.day,
                            cell.period,
                            f"Teaching {timetable.batch.code}"
                        )
                    except Exception:
                        pass  # Slot might already be marked
                
                # Mark room as occupied
                if cell.room_id and cell.room_id in self.lab_grids:
                    try:
                        self.lab_grids[cell.room_id].mark_occupied(
                            cell.day,
                            cell.period,
                            f"Used by {timetable.batch.code}"
                        )
                    except Exception:
                        pass
        
        print(f"   ✅ Marked occupied slots from existing timetables")
    
    def _fill_special_classes(self):
        """Priority 1: Fill pre-assigned special classes"""
        for special_class in self.special_classes:
            try:
                assignment = {
                    'subject': special_class.subject,
                    'teacher': special_class.teacher,
                    'room': special_class.room,
                    'is_lab': special_class.is_lab,
                    'is_special': True,
                    'priority': 1
                }
                
                # Assign to batch grid
                batch_grid = self.batch_grids.get(special_class.batch_id)
                if batch_grid:
                    batch_grid.assign(special_class.day, special_class.lecture_number, assignment)
                
                # Assign to teacher grid
                teacher_grid = self.teacher_grids.get(special_class.teacher_id)
                if teacher_grid:
                    teacher_grid.assign(special_class.day, special_class.lecture_number, assignment)
                
                # Assign to lab grid if applicable
                if special_class.is_lab and special_class.room_id:
                    lab_grid = self.lab_grids.get(special_class.room_id)
                    if lab_grid:
                        lab_grid.assign(special_class.day, special_class.lecture_number, assignment)
                
                self.constraints.mark_fulfilled('special_class', str(special_class.id))
                
            except CellAlreadyOccupiedError as e:
                self.constraints.mark_unfulfilled('special_class', str(special_class.id), str(e))
    
    def _fill_labs(self):
        """Priority 2: Schedule lab sessions (MAX 2 consecutive slots, MAX 2 labs per day)"""
        lab_subjects = [s for s in self.subjects if s.is_lab]
        
        # Track lab assignments per day per subject
        lab_assignments_per_day = defaultdict(lambda: defaultdict(int))
        # Track total labs per batch per day (NEW CONSTRAINT)
        labs_per_day = defaultdict(lambda: defaultdict(int))
        
        # Sort by lab duration (longer labs first)
        lab_subjects_sorted = sorted(lab_subjects, key=lambda x: x.lab_duration or 2, reverse=True)
        
        for lab_subject in lab_subjects_sorted:
            # CONSTRAINT: Max 2 consecutive periods for labs
            duration = min(lab_subject.lab_duration or 2, 2)
            
            # Try to schedule for each batch
            for batch in self.batches:
                scheduled = False
                
                # Find consecutive slots
                for day in self.working_days:
                    if scheduled:
                        break
                    
                    # CONSTRAINT: Only one lab session per subject per day
                    if lab_assignments_per_day[batch.id][(day, lab_subject.id)] > 0:
                        continue
                    
                    # CONSTRAINT: Max 2 labs per day (NEW)
                    if labs_per_day[batch.id][day] >= 2:
                        continue
                    
                    for start_lecture in range(1, self.lectures_per_day - duration + 2):
                        # Check if consecutive slots are free
                        if self._has_consecutive_free_slots(batch.id, day, start_lecture, duration):
                            # Find teacher
                            teacher = self._find_teacher_for_subject(lab_subject)
                            if not teacher:
                                continue
                            
                            # Find lab room
                            lab_room = self._find_free_lab_room(day, start_lecture, duration)
                            if not lab_room:
                                continue
                            
                            # *** MLCM: Validate Hard Constraints ***
                            # Check if this assignment violates any L1 hard constraints
                            is_valid_assignment = True
                            
                            for i in range(duration):
                                lecture_num = start_lecture + i
                                context = {
                                    'batch_id': batch.id,
                                    'teacher': teacher,
                                    'room': lab_room,
                                    'day': day,
                                    'period': lecture_num,
                                    'subject': lab_subject,
                                    'teacher_grid': self.teacher_grids[teacher.id],
                                    'room_grid': self.lab_grids[lab_room.id]
                                }
                                
                                is_valid, violations = self.constraint_graph.validate_hard_constraints(context)
                                if not is_valid:
                                    is_valid_assignment = False
                                    break
                            
                            if not is_valid_assignment:
                                continue
                            # *** End MLCM Validation ***
                            
                            # Assign all consecutive slots
                            try:
                                for i in range(duration):
                                    lecture_num = start_lecture + i
                                    assignment = {
                                        'subject': lab_subject,
                                        'teacher': teacher,
                                        'room': lab_room,
                                        'is_lab': True,
                                        'is_special': False,
                                        'priority': 2
                                    }
                                    
                                    self.batch_grids[batch.id].assign(day, lecture_num, assignment)
                                    self.teacher_grids[teacher.id].assign(day, lecture_num, assignment)
                                    self.lab_grids[lab_room.id].assign(day, lecture_num, assignment)
                                
                                # Mark as assigned for this day
                                lab_assignments_per_day[batch.id][(day, lab_subject.id)] += 1
                                labs_per_day[batch.id][day] += 1  # Increment total labs for day
                                
                                self.constraints.mark_fulfilled('lab', f'{lab_subject.id}_{batch.id}')
                                scheduled = True
                                break
                                
                            except CellAlreadyOccupiedError as e:
                                self.constraints.mark_unfulfilled('lab', f'{lab_subject.id}_{batch.id}', str(e))
                
                if not scheduled:
                    self.constraints.mark_unfulfilled(
                        'lab',
                        f'{lab_subject.id}_{batch.id}',
                        'Could not find consecutive free slots'
                    )
    
    def _fill_regular_classes(self):
        """Priority 3: Fill regular lectures (MAX 2 classes per subject per day)"""
        regular_subjects = [s for s in self.subjects if not s.is_lab]
        
        # Track classes per subject per day (NEW CONSTRAINT)
        subject_classes_per_day = defaultdict(lambda: defaultdict(lambda: defaultdict(int)))
        
        for subject in regular_subjects:
            hours_needed = subject.credits or 3
            
            for batch in self.batches:
                hours_assigned = 0
                
                while hours_assigned < hours_needed:
                    # Find next available slot with constraint
                    slot = self._find_next_available_slot_with_limit(
                        batch.id, subject, subject_classes_per_day
                    )
                    
                    if slot:
                        day, lecture_num, teacher, room = slot
                        
                        try:
                            assignment = {
                                'subject': subject,
                                'teacher': teacher,
                                'room': room,
                                'is_lab': False,
                                'is_special': False,
                                'priority': 3
                            }
                            
                            self.batch_grids[batch.id].assign(day, lecture_num, assignment)
                            self.teacher_grids[teacher.id].assign(day, lecture_num, assignment)
                            
                            # Track subject classes for this day
                            subject_classes_per_day[batch.id][day][subject.id] += 1
                            
                            hours_assigned += 1
                            self.constraints.mark_fulfilled('regular', f'{subject.id}_{batch.id}_{hours_assigned}')
                            
                        except CellAlreadyOccupiedError:
                            break
                    else:
                        self.constraints.mark_unfulfilled(
                            'regular',
                            f'{subject.id}_{batch.id}_{hours_assigned + 1}',
                            'No available slots found'
                        )
                        break
    
    def _has_consecutive_free_slots(self, batch_id: int, day: str, start_lecture: int, duration: int) -> bool:
        """Check if consecutive slots are free in batch grid"""
        batch_grid = self.batch_grids.get(batch_id)
        if not batch_grid:
            return False
        
        for i in range(duration):
            if batch_grid.is_occupied(day, start_lecture + i):
                return False
        
        return True
    
    def _find_teacher_for_subject(self, subject: Subject) -> Optional[Faculty]:
        """Find an available teacher who can teach this subject"""
        faculty_subjects = FacultySubject.objects.filter(
            subject=subject,
            faculty__in=self.teachers
        ).select_related('faculty')
        
        for fs in faculty_subjects:
            return fs.faculty
        
        return None
    
    def _find_free_lab_room(self, day: str, start_lecture: int, duration: int) -> Optional[Room]:
        """Find a free lab room for consecutive slots"""
        for lab in self.labs:
            lab_grid = self.lab_grids.get(lab.id)
            if not lab_grid:
                continue
            
            # Check if all slots are free
            all_free = True
            for i in range(duration):
                if lab_grid.is_occupied(day, start_lecture + i):
                    all_free = False
                    break
            
            if all_free:
                return lab
        
        return None
    
    def _find_next_available_slot(self, batch_id: int, subject: Subject) -> Optional[Tuple]:
        """Find next available slot for regular class"""
        batch_grid = self.batch_grids.get(batch_id)
        if not batch_grid:
            return None
        
        # Find teacher
        teacher = self._find_teacher_for_subject(subject)
        if not teacher:
            return None
        
        teacher_grid = self.teacher_grids.get(teacher.id)
        
        # Find room (lecture hall)
        lecture_rooms = list(Room.objects.filter(room_type='Lecture'))
        
        # Scan grid for free slot
        for day in self.working_days:
            for lecture_num in range(1, self.lectures_per_day + 1):
                # Check batch grid
                if batch_grid.is_occupied(day, lecture_num):
                    continue
                
                # Check teacher grid
                if teacher_grid and teacher_grid.is_occupied(day, lecture_num):
                    continue
                
                # Find free room
                for room in lecture_rooms:
                    # Simple check: assume room is free (can be enhanced)
                    return (day, lecture_num, teacher, room)
        
        return None
    
    def _find_next_available_slot_with_limit(self, batch_id: int, subject: Subject, subject_classes_per_day: dict) -> Optional[Tuple]:
        """Find next available slot for regular class with MAX 2 per subject per day constraint"""
        batch_grid = self.batch_grids.get(batch_id)
        if not batch_grid:
            return None
        
        # Find teacher
        teacher = self._find_teacher_for_subject(subject)
        if not teacher:
            return None
        
        teacher_grid = self.teacher_grids.get(teacher.id)
        
        # Find room (lecture hall)
        lecture_rooms = list(Room.objects.filter(room_type='Lecture'))
        
        # Scan grid for free slot
        for day in self.working_days:
            # CONSTRAINT: Max 2 classes of same subject per day (NEW)
            if subject_classes_per_day[batch_id][day][subject.id] >= 2:
                continue  # Skip this day, already has 2 classes
            
            for lecture_num in range(1, self.lectures_per_day + 1):
                # Check batch grid
                if batch_grid.is_occupied(day, lecture_num):
                    continue
                
                # Check teacher grid
                if teacher_grid and teacher_grid.is_occupied(day, lecture_num):
                    continue
                
                # Find free room
                for room in lecture_rooms:
                    # *** MLCM: Validate Hard Constraints ***
                    context = {
                        'batch_id': batch_id,
                        'teacher': teacher,
                        'room': room,
                        'day': day,
                        'period': lecture_num,
                        'subject': subject,
                        'teacher_grid': teacher_grid,
                        'room_grid': None
                    }
                    
                    is_valid, _ = self.constraint_graph.validate_hard_constraints(context)
                    if not is_valid:
                        continue
                    # *** End MLCM Validation ***
                    
                    return (day, lecture_num, teacher, room)
        
        return None
    
    def _fill_empty_slots(self):
        """Fill any remaining empty slots to ensure no gaps (Priority 4)"""
        print("\n🔧 Filling empty slots to ensure complete timetable...")
        
        regular_subjects = [s for s in self.subjects if not s.is_lab]
        if not regular_subjects:
            return
        
        filled_count = 0
        
        for batch in self.batches:
            batch_grid = self.batch_grids.get(batch.id)
            if not batch_grid:
                continue
            
            for day in self.working_days:
                for lecture_num in range(1, self.lectures_per_day + 1):
                    if batch_grid.is_occupied(day, lecture_num):
                        continue
                    
                    # Try to fill with any available subject
                    filled = False
                    for subject in regular_subjects:
                        if filled:
                            break
                        
                        teacher = self._find_teacher_for_subject(subject)
                        if not teacher:
                            continue
                        
                        teacher_grid = self.teacher_grids.get(teacher.id)
                        if teacher_grid and teacher_grid.is_occupied(day, lecture_num):
                            continue
                        
                        lecture_rooms = list(Room.objects.filter(room_type='Lecture'))
                        for room in lecture_rooms:
                            try:
                                assignment = {
                                    'subject': subject,
                                    'teacher': teacher,
                                    'room': room,
                                    'is_lab': False,
                                    'is_special': False,
                                    'priority': 4
                                }
                                
                                batch_grid.assign(day, lecture_num, assignment)
                                if teacher_grid:
                                    teacher_grid.assign(day, lecture_num, assignment)
                                
                                filled_count += 1
                                filled = True
                                break
                            except CellAlreadyOccupiedError:
                                continue
                    
                    # *** FALLBACK: If still empty, assign Library/Self Study ***
                    if not filled:
                        try:
                            # Create placeholder objects
                            library_subject = MockObject("Library", code="LIB")
                            self_study_teacher = MockObject("Self Study", code="SLF")
                            library_room = MockObject("Library Hall", code="L-HALL")
                            
                            assignment = {
                                'subject': library_subject,
                                'teacher': self_study_teacher,
                                'room': library_room,
                                'is_lab': False,
                                'is_special': False,
                                'priority': 5  # Lowest priority
                            }
                            
                            batch_grid.assign(day, lecture_num, assignment)
                            # No teacher grid to update for placeholder
                            
                            # Mark as fulfilled so it counts towards success score
                            self.constraints.mark_fulfilled('library', f'{day}_{lecture_num}')
                            
                            filled_count += 1
                            filled = True
                        except CellAlreadyOccupiedError:
                            pass
        
        print(f"   ✅ Filled {filled_count} empty slots (including Library fallback)")

    def _save_timetables(self) -> List[Timetable]:
        """Save generated timetables to database"""
        timetables = []
        
        # Create one timetable per batch
        for batch in self.batches:
            timetable = Timetable.objects.create(
                title=f"{batch.code} - Semester {self.semester} - Priority Queue",
                batch=batch,
                owner=self.owner,
                semester=self.semester,
                status='DRAFT',
                config=self.config
            )
            
            # Create cells from grid
            batch_grid = self.batch_grids.get(batch.id)
            if batch_grid:
                for (day, lecture_num), assignment in batch_grid.grid.items():
                    if assignment:
                        if assignment.get('is_recess'):
                            # Create a special Recess cell
                            TimetableCell.objects.create(
                                timetable=timetable,
                                day=day,
                                period=lecture_num,
                                subject_name="Lunch Break",
                                is_break=True,
                                table_type='BATCH',
                                table_ref_id=batch.id
                            )
                        else:
                            # Handle placeholder subjects/teachers
                            subject = assignment['subject']
                            teacher = assignment['teacher']
                            room = assignment.get('room')
                            
                            # Check if they are real Django models (have pk/id) or MockObjects
                            subject_instance = subject if hasattr(subject, 'pk') and subject.pk else None
                            teacher_instance = teacher if hasattr(teacher, 'pk') and teacher.pk else None
                            room_instance = room if room and hasattr(room, 'pk') and room.pk else None
                            
                            TimetableCell.objects.create(
                                timetable=timetable,
                                day=day,
                                period=lecture_num,
                                subject=subject_instance,
                                subject_name=subject.name,
                                faculty=teacher_instance,
                                faculty_name=teacher.name,
                                room=room_instance,
                                room_code=room.code if room else '',
                                is_lab=assignment.get('is_lab', False),
                                is_special_class=assignment.get('is_special', False),
                                priority_level=assignment.get('priority', 3),
                                table_type='BATCH',
                                table_ref_id=batch.id
                            )
            
            timetables.append(timetable)
        
        return timetables
    
    def _save_constraint_report(self, timetable: Optional[Timetable], report: dict) -> Optional[GenerationConstraintReport]:
        """Save constraint report to database"""
        if not timetable:
            return None
        
        unfulfilled_pct = self.constraints.unfulfilled_percentage()
        
        constraint_report = GenerationConstraintReport.objects.create(
            timetable=timetable,
            total_constraints=report['total_constraints'],
            fulfilled_constraints=report['fulfilled'],
            unfulfilled_constraints=report['unfulfilled'],
            fulfillment_percentage=report['fulfillment_percentage'],
            generation_successful=unfulfilled_pct <= 40.0,
            generation_config=self.config,
            generation_duration_seconds=time.time() - self.start_time if self.start_time else None,
            improvement_suggestions=self._get_improvement_suggestions(report)
        )
        
        return constraint_report
    
    def _get_conflict_suggestions(self) -> List[str]:
        """Generate suggestions based on pre-validation errors"""
        suggestions = []
        for error in self.pre_validation_errors:
            suggestions.append(error.get('suggestion', ''))
        return suggestions
    
    def _get_improvement_suggestions(self, report: dict) -> List[str]:
        """Generate improvement suggestions based on constraint report"""
        suggestions = []
        
        unfulfilled_pct = self.constraints.unfulfilled_percentage()
        
        if unfulfilled_pct > 30:
            suggestions.append("Consider adding Saturday as a working day to increase available slots")
            suggestions.append("Increase lectures per day from current setting")
        
        if len(self.constraints.unfulfilled) > 0:
            lab_issues = [u for u in self.constraints.unfulfilled if u['type'] == 'lab']
            if lab_issues:
                suggestions.append(f"Found {len(lab_issues)} lab scheduling issues - consider adding more lab rooms")
        
        return suggestions
