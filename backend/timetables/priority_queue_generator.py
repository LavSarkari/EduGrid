"""
Priority Queue-Based Timetable Generator
Uses 3-tier priority system with simultaneously multi-table filling
"""
import time
import copy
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
from students.models import StudentElective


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
    
    def __init__(self, config: dict, owner, randomize: bool = False, optimization_strategy: str = 'BALANCED'):
        self.config = config
        self.owner = owner
        self.randomize = randomize
        self.optimization_strategy = optimization_strategy
        
        # Configuration
        self.working_days = config['working_days']
        self.lectures_per_day = config['lectures_per_day']
        self.batch_ids = config['batch_ids']
        self.semester = config['semester']
        self.selected_electives = config.get('selected_electives', []) # List of allowed elective subject IDs
        
        # Calculate Recess Period
        if self.lectures_per_day % 2 == 0:
            self.recess_period = (self.lectures_per_day // 2) + 1
        else:
            self.recess_period = ((self.lectures_per_day + 1) // 2) + 1
            
        # Loaded data
        self.batches = []
        self.teachers = []
        self.labs = []
        self.subjects = []
        self.special_classes = []
        
        # Grids
        self.batch_grids: Dict[int, TimetableGrid] = {}
        self.teacher_grids: Dict[int, TimetableGrid] = {}
        self.lab_grids: Dict[int, TimetableGrid] = {} # Deprecated, use room_grids
        self.room_grids: Dict[int, TimetableGrid] = {} # Unified room grids
        
        # Constraint tracking
        self.constraints = ConstraintTracker()
        
        # Pre-validation errors
        self.pre_validation_errors = []
        
        # Generation results
        self.timetables = []
        self.start_time = None
        
        # Dynamic Conflict List (Global Registry)
        # Structure: type -> day -> period -> Set[ids]
        self.global_busy_list = {
            'teacher': defaultdict(lambda: defaultdict(set)),
            'room': defaultdict(lambda: defaultdict(set))
        }
        
        # Workload Tracking
        self.workload_tracker = defaultdict(int) # teacher_id -> total_hours
        self.daily_workload_tracker = defaultdict(lambda: defaultdict(int)) # teacher_id -> day -> hours
        
        # NEP 2020 Workload Limits (Hours/Week)
        # NEP 2020 Workload Limits (Hours/Week)
        self.MAX_WORKLOAD = {}
        try:
            from faculty.models import RankWorkload
            rank_workloads = RankWorkload.objects.all()
            if rank_workloads.exists():
                for rw in rank_workloads:
                    self.MAX_WORKLOAD[rw.rank] = rw.max_workload
            else:
                # Fallback defaults if DB is empty
                self.MAX_WORKLOAD = {
                    'Professor': 14,
                    'Associate Professor': 14,
                    'Assistant Professor': 16,
                    'Head of Department': 12,
                    'Lecturer': 18,
                }
        except Exception as e:
            print(f"Error loading rank workloads: {e}")
            self.MAX_WORKLOAD = {
                'Professor': 14,
                'Associate Professor': 14,
                'Assistant Professor': 16,
                'Head of Department': 12,
                'Lecturer': 18,
            }
        
        # Ensure default exists
        if 'default' not in self.MAX_WORKLOAD:
            self.MAX_WORKLOAD['default'] = 16
        
    def generate(self, num_candidates=1) -> List[dict]:
        """Main generation workflow - Generates N candidates"""
        self.start_time = time.time()
        candidates = []
        
        for i in range(num_candidates):
            print(f"Generating Candidate {i+1}/{num_candidates}")
            
            # Reset state for new candidate
            self._reset_state()
            
            # Randomize if it's not the first one, or if explicitly requested
            if i > 0 or self.randomize:
                self.randomize = True
                self._randomize_data()
            
            try:
                # Step 1: Load data (if not loaded)
                if not self.batches:
                    self._load_data()
                
                # Step 2: Pre-validate (only once)
                if i == 0 and not self.pre_validate():
                    return [{
                        'success': False,
                        'error_type': 'PRE_VALIDATION_FAILED',
                        'conflicts': self.pre_validation_errors
                    }]
                
                # Step 3: Initialize grids
                self._initialize_grids()
                
                # Step 4-6: Fill Slots
                self._fill_special_classes()
                self._fill_labs()
                self._fill_elective_groups() # NEW: Priority 2.5
                self._fill_regular_classes()
                self._fill_empty_slots()
                
                # Step 7: Calculate Metrics
                report = self.constraints.get_report()
                score = self._calculate_quality_score(report)
                
                candidates.append({
                    'grids': {
                        'batch': copy.deepcopy(self.batch_grids),
                        'teacher': copy.deepcopy(self.teacher_grids),
                        'room': copy.deepcopy(self.room_grids) # Use room_grids instead of lab_grids
                    },
                    'score': score,
                    'report': report,
                    'constraints': copy.deepcopy(self.constraints)
                })
                
            except Exception as e:
                import traceback
                traceback.print_exc()
                print(f"Candidate {i+1} failed: {e}")
                
        # Sort by score descending
        candidates.sort(key=lambda x: x['score'], reverse=True)
        return candidates

    def save_candidate(self, candidate, owner) -> List[Timetable]:
        """Save a specific candidate to the database"""
        saved_timetables = []
        grids = candidate['grids']['batch']
        
        with transaction.atomic():
            for batch_id, grid_obj in grids.items():
                batch = next((b for b in self.batches if b.id == batch_id), None)
                if not batch: continue
                
                timetable = Timetable.objects.create(
                    batch=batch,
                    semester=self.semester,
                    status='DRAFT',
                    title=f"{batch.code} - Sem {self.semester} Timetable",
                    owner=owner,
                    quality_score=candidate['score']
                )
                
                # Save Cells
                for (day, period), assignments in grid_obj.grid.items():
                    if not assignments:
                        continue
                        
                    # Handle if assignments is not a list (backward compatibility)
                    if not isinstance(assignments, list):
                        assignments = [assignments]
                        
                    for assignment in assignments:
                        if assignment.get('is_recess'):
                            TimetableCell.objects.create(
                                timetable=timetable,
                                day=day,
                                period=period,
                                is_break=True,
                                subject=None,
                                faculty=None,
                                room=None,
                                is_lab=False
                            )
                            continue

                        # Handle Guest Lecturer / Mock Objects (Negative IDs)
                        subject = assignment['subject']
                        teacher = assignment['teacher']
                        room = assignment['room']
                        
                        subject_fk = subject
                        subject_name = subject.name if subject else ""
                        
                        # Check for mock subject (negative ID)
                        if subject and getattr(subject, 'id', 0) < 0:
                            subject_fk = None
                            
                        teacher_fk = teacher
                        teacher_name = teacher.name if teacher else ""
                        
                        # Check for mock teacher (negative ID)
                        if teacher and getattr(teacher, 'id', 0) < 0:
                            teacher_fk = None
                            
                        # Extract basket info if present
                        basket_id = assignment.get('basket_id')

                        TimetableCell.objects.create(
                            timetable=timetable,
                            day=day,
                            period=period,
                            subject=subject_fk,
                            subject_name=subject_name,
                            faculty=teacher_fk,
                            faculty_name=teacher_name,
                            room=room,
                            is_lab=assignment.get('is_lab', False),
                            is_elective=assignment.get('is_elective', False),
                            basket_id=basket_id
                        )
                
                saved_timetables.append(timetable)
            
            # Save Report
            self._save_constraint_report(saved_timetables[0] if saved_timetables else None, candidate['report'])
            
        return saved_timetables

    def _reset_state(self):
        """Reset grids and constraints for new candidate"""
        self.batch_grids = {}
        self.teacher_grids = {}
        self.lab_grids = {}
        self.room_grids = {}
        self.constraints = ConstraintTracker()
        
        # Reset Global Lists and Trackers
        self.global_busy_list = {
            'teacher': defaultdict(lambda: defaultdict(set)),
            'room': defaultdict(lambda: defaultdict(set))
        }
        self.workload_tracker = defaultdict(int)
        self.daily_workload_tracker = defaultdict(lambda: defaultdict(int))
        
        # Track classes per subject per day
        self.subject_classes_per_day = defaultdict(lambda: defaultdict(lambda: defaultdict(int)))

    def _randomize_data(self):
        """Shuffle data for variation"""
        import random
        random.shuffle(self.subjects)
        random.shuffle(self.teachers)
        # Re-sort subjects to keep Labs priority but shuffled within
        lab_subjects = [s for s in self.subjects if s.is_lab]
        other_subjects = [s for s in self.subjects if not s.is_lab]
        self.subjects = lab_subjects + other_subjects

    def _calculate_quality_score(self, report):
        """Calculate a quality score 0-100"""
        base_score = 100
        unfulfilled = 100.0 - report['fulfillment_percentage']
        base_score -= unfulfilled
        return max(0, round(base_score, 2))

    def generate_suggestions(self, candidate):
        """Generate suggestions based on candidate report"""
        report = candidate['report']
        suggestions = []
        if report['fulfillment_percentage'] < 100.0:
            suggestions.append("Check teacher availability for unassigned subjects.")
        return suggestions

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
        
        # Load Ad-Hoc Special Classes from Config
        adhoc_classes = self.config.get('special_classes', [])
        if adhoc_classes:
            print(f"Loading {len(adhoc_classes)} ad-hoc special classes...")
            for i, ac in enumerate(adhoc_classes):
                try:
                    # Create temporary/Mock objects for Guest Lecturers/Subjects
                    # We use negative IDs to avoid collision with real DB IDs
                    
                    # Mock Teacher
                    teacher = Faculty(
                        id=-1000 - i, 
                        name=ac['teacher_name'],
                        email=f"guest_{i}@example.com"
                    )
                    
                    # Mock Subject
                    subject = Subject(
                        id=-1000 - i,
                        name=ac['subject_name'],
                        code=f"SPL_{i}"
                    )
                    
                    # Create mock object
                    mock_sc = SpecialClass(
                        batch=self.batches[0], # Default to first batch
                        subject=subject,
                        teacher=teacher,
                        day=ac['day'],
                        lecture_number=ac['period'],
                        semester=self.semester,
                        is_active=True
                    )
                    self.special_classes.append(mock_sc)
                except Exception as e:
                    print(f"Failed to load ad-hoc special class: {e}")
        
        # Load subjects from curriculum
        batch_course_ids = [b.course_id for b in self.batches if b.course_id]
        batch_years = [b.year for b in self.batches]
        
        # Normalize semester
        semester_relative = 1 if self.semester % 2 != 0 else 2
        
        curriculum_entries = Curriculum.objects.filter(
            course_id__in=batch_course_ids,
            year__in=batch_years,
            semester=semester_relative
        ).select_related('subject')
        
        self.subjects = [entry.subject for entry in curriculum_entries]

        # FILTER: If selected_electives provided, remove unselected electives
        if self.selected_electives and len(self.selected_electives) > 0:
            filtered_subjects = []
            for sub in self.subjects:
                # Keep if NOT elective (Core, Lab) OR if ID is in selected list
                if not sub.is_elective or sub.id in self.selected_electives:
                    filtered_subjects.append(sub)
            
            # Warn if count dropped
            if len(filtered_subjects) < len(self.subjects):
                print(f"Filtered electives: {len(self.subjects)} -> {len(filtered_subjects)} subjects")
            
            self.subjects = filtered_subjects
        
        # Load teachers
        dept_ids = [b.department_id for b in self.batches if b.department_id]
        self.teachers = list(Faculty.objects.filter(department_id__in=dept_ids))
        
        # Load labs (rooms with type='Lab')
        self.labs = list(Room.objects.filter(room_type='Lab'))
        
        # Sort Subjects by Priority: Labs > Core > Elective
        # We assume 'is_lab' is on Subject model. For Core/Elective, we might need a field or assumption.
        # Assuming 'is_lab' is the primary differentiator for now.
        self.subjects.sort(key=lambda s: (not s.is_lab, s.name))

        # NEW: Randomize data order if requested (for retries)
        if self.randomize:
            self._randomize_data()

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
                'severity': 'WARNING',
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
        all_timetables = Timetable.objects.filter(
            semester=self.semester,
            status__in=['APPROVED', 'ACTIVE', 'DRAFT']
        ).exclude(
            batch__in=self.batches  # Exclude current batches being generated
        ).select_related('batch')
        
        if not all_timetables.exists():
            return
            
        # Group by batch
        batch_timetables = defaultdict(list)
        for tt in all_timetables:
            batch_timetables[tt.batch_id].append(tt)
            
        # Select ONE representative per batch
        selected_timetables = []
        for batch_id, tts in batch_timetables.items():
            # Priority: APPROVED > ACTIVE > DRAFT (Highest Score)
            approved = [t for t in tts if t.status == 'APPROVED']
            if approved:
                selected_timetables.append(approved[0])
                continue
                
            active = [t for t in tts if t.status == 'ACTIVE']
            if active:
                selected_timetables.append(active[0])
                continue
                
            # If only drafts, pick best score
            drafts = [t for t in tts if t.status == 'DRAFT']
            if drafts:
                drafts.sort(key=lambda x: x.quality_score or 0, reverse=True)
                selected_timetables.append(drafts[0])
        
        print(f"\nLoading {len(selected_timetables)} existing timetables to prevent conflicts...")
        
        # Mark teachers and rooms as occupied based on existing cells
        for timetable in selected_timetables:
            cells = TimetableCell.objects.filter(timetable=timetable).select_related('faculty', 'room')
            
            for cell in cells:
                # Mark teacher as occupied
                if cell.faculty_id:
                    # Add to Global Dynamic List
                    self.global_busy_list['teacher'][cell.day][cell.period].add(cell.faculty_id)
                    
                    # Track Workload
                    self.workload_tracker[cell.faculty_id] += 1
                    self.daily_workload_tracker[cell.faculty_id][cell.day] += 1
                    
                    if cell.faculty_id in self.teacher_grids:
                        try:
                            self.teacher_grids[cell.faculty_id].mark_occupied(
                                cell.day,
                                cell.period,
                                f"Teaching {timetable.batch.code}"
                            )
                        except Exception:
                            pass
                
                # Mark room as occupied
                if cell.room_id:
                    # Add to Global Dynamic List
                    self.global_busy_list['room'][cell.day][cell.period].add(cell.room_id)
                    
                    if cell.room_id in self.lab_grids:
                        try:
                            self.lab_grids[cell.room_id].mark_occupied(
                                cell.day,
                                cell.period,
                                f"Used by {timetable.batch.code}"
                            )
                        except Exception:
                            pass
                    # Also mark in unified room_grids if present
                    if cell.room_id in self.room_grids:
                         try:
                            self.room_grids[cell.room_id].mark_occupied(
                                cell.day,
                                cell.period,
                                f"Used by {timetable.batch.code}"
                            )
                         except Exception:
                            pass
        
        print(f"   Marked occupied slots from existing timetables")
    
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
        """Priority 2: Schedule lab sessions (MAX 2 consecutive slots, MAX 1 lab per day)"""
        lab_subjects = [s for s in self.subjects if s.is_lab]
        
        # Track lab assignments per day per subject
        lab_assignments_per_day = defaultdict(lambda: defaultdict(int))
        # Track total labs per batch per day (NEW CONSTRAINT: Max 1)
        labs_per_day = defaultdict(lambda: defaultdict(int))
        
        # Sort by lab duration (longer labs first)
        lab_subjects_sorted = sorted(lab_subjects, key=lambda x: x.lab_duration or 2, reverse=True)
        
        for lab_subject in lab_subjects_sorted:
            # CONSTRAINT: Max 2 consecutive periods for labs
            duration = min(lab_subject.lab_duration or 2, 2)
            
            # Try to schedule for each batch
            for batch in self.batches:
                scheduled = False
                
                # CONSTRAINT: Labs only in 2nd half (after recess)
                # Start checking from recess_period + 1
                start_period_index = self.recess_period + 1
                
                # Try to find a slot
                assigned = False
                # Randomize days to avoid stacking everything on Monday
                days = list(self.working_days)
                if self.randomize:
                    import random
                    random.shuffle(days)
                    
                for day in days:
                    if assigned: break
                    
                    # Check max labs per day
                    if labs_per_day[batch.id][day] >= 1:
                        continue
                    
                    # Check slots in 2nd half
                    # We need 'duration' consecutive slots
                    # Range: from start_period_index to (lectures_per_day - duration + 1)
                    possible_starts = list(range(start_period_index, self.lectures_per_day - duration + 2))
                    
                    if not possible_starts:
                        continue
                        
                    if self.randomize:
                        random.shuffle(possible_starts)
                        
                    for start_lecture in possible_starts:
                        if assigned: break
                        
                        # Check consecutive slots
                        slots_ok = True
                        for i in range(duration):
                            lecture_num = start_lecture + i
                            # Check batch availability
                            if self.batch_grids[batch.id].is_occupied(day, lecture_num):
                                slots_ok = False
                                break
                            
                            # Find teacher
                            teacher = self._find_teacher_for_subject(lab_subject)
                            if not teacher:
                                slots_ok = False
                                break
                                
                            # Check teacher availability
                            if self.teacher_grids[teacher.id].is_occupied(day, lecture_num):
                                slots_ok = False
                                break
                                
                            # Check Global Dynamic List (Teacher)
                            if teacher.id in self.global_busy_list['teacher'][day][lecture_num]:
                                slots_ok = False
                                break
                                
                            # Find lab room
                            lab_room = self._find_free_lab_room(day, start_lecture, duration)
                            if not lab_room:
                                slots_ok = False
                                break
                                
                        if slots_ok:
                            # Re-find teacher and room (redundant but safe)
                            teacher = self._find_teacher_for_subject(lab_subject)
                            lab_room = self._find_free_lab_room(day, start_lecture, duration)
                            
                            # Assign
                            try:
                                for i in range(duration):
                                    lecture_num = start_lecture + i
                                    assignment = {
                                        'subject': lab_subject,
                                        'teacher': teacher,
                                        'room': lab_room,
                                        'is_lab': True,
                                        'is_recess': False,
                                        'priority': 2
                                    }
                                    self.batch_grids[batch.id].assign(day, lecture_num, assignment)
                                    self.teacher_grids[teacher.id].assign(day, lecture_num, assignment)
                                    self.lab_grids[lab_room.id].assign(day, lecture_num, assignment)
                                    
                                    # Track Workload
                                    self.workload_tracker[teacher.id] += 1
                                    self.daily_workload_tracker[teacher.id][day] += 1
                                    
                                labs_per_day[batch.id][day] += 1
                                assigned = True
                                scheduled = True
                                self.constraints.mark_fulfilled('LAB_PLACEMENT', f"{lab_subject.name} - {batch.code}")
                                break
                            except CellAlreadyOccupiedError:
                                continue
                
                if not scheduled:
                    self.constraints.mark_unfulfilled(
                        'lab',
                        f'{lab_subject.id}_{batch.id}',
                        'Could not find consecutive free slots in 2nd half'
                    )

    def _fill_elective_groups(self):
        """Priority 2.5: Fill Elective Groups (Parallel Scheduling)"""
        elective_subjects = [s for s in self.subjects if s.is_elective and s.basket_id]
        
        if not elective_subjects:
            return

        # Group by Basket
        baskets = defaultdict(list)
        for s in elective_subjects:
            baskets[s.basket_id].append(s)
            
        print(f"   Scheduling {len(baskets)} elective baskets...")
        
        # Detect Inter-Basket Conflicts (Shared Students)
        # basket_conflicts[basket_id] = set(other_basket_ids)
        basket_conflicts = defaultdict(set)
        
        # Optimization: Pre-fetch all student selections
        # Map: basket_id -> set(student_ids)
        basket_students = defaultdict(set)
        
        # Query DB for student enrollments in these baskets
        basket_ids = list(baskets.keys())
        selections = StudentElective.objects.filter(basket_id__in=basket_ids)
        
        for sel in selections:
            basket_students[sel.basket_id].add(sel.student_id)
            
        # Compare baskets for overlap
        for b1 in basket_ids:
            for b2 in basket_ids:
                if b1 >= b2: continue
                # sensitive check: if ANY intersection of students
                if not basket_students[b1].isdisjoint(basket_students[b2]):
                    basket_conflicts[b1].add(b2)
                    basket_conflicts[b2].add(b1)
                    print(f"      ⚠️ Basket {b1} conflicts with Basket {b2} (Student Overlap)")

        # Schedule each Basket
        # Heuristic: Schedule larger baskets (more subjects) first? Or simply iterate.
        sorted_baskets = sorted(baskets.items(), key=lambda x: len(x[1]), reverse=True)
        
        # Track assigned time slots for baskets to enforce conflicts
        # basket_slots[basket_id] = set((day, lecture_num))
        basket_slots = defaultdict(set)
        
        for basket_id, subjects in sorted_baskets:
            # We need to find N slots (based on credits) where ALL subjects in basket can be scheduled
            # Assumption: All electives in a basket have same credits/frequency. Take max.
            hours_needed = max(s.credits or 3 for s in subjects)
            
            hours_assigned = 0
            attempts = 0
            
            while hours_assigned < hours_needed and attempts < 50:
                attempts += 1
                
                # Find a Common Free Slot for ALL subjects in this basket
                # Rules:
                # 1. Slot must be free for Batch (CORE) calculation?
                #    Yes, the batch grid itself must effectively be 'free' from CORE subjects.
                #    Actually, since we allow parallel, we just need to check if *ANY* existing assignment is CORE.
                #    If existing assignment is ELECTIVE(Basket X), and X clashes with Current Basket, then Block.
                # 2. Teacher must be free for EACH subject.
                # 3. Room must be free for EACH subject.
                
                # Iterate all slots
                days = list(self.working_days)
                if self.randomize:
                    import random
                    random.shuffle(days)
                
                found_slot = None
                
                for day in days:
                    if found_slot: break
                    
                    # Periods
                    periods = list(range(1, self.lectures_per_day + 1))
                    if self.randomize:
                        random.shuffle(periods)
                        
                    for period in periods:
                        if found_slot: break
                        
                        # --- VALIDATION START ---
                        
                        # 1. Check Batch Availability (No Core Clash, No Basket Clash)
                        # We used to check 'is_occupied', but now grid is list.
                        # Logic:
                        # - If list is empty: OK.
                        # - If list has assignments:
                        #   - If any is CORE/LAB (priority != 2.5): FAIL (Slot taken by core).
                        #   - If all are ELECTIVE (priority == 2.5/custom):
                        #     - Check Basket Conflict.
                        #     - If assigned_basket in basket_conflicts[current_basket]: FAIL.
                        #     - If assigned_basket == current_basket: FAIL (Already scheduled here? No, loop handles uniqueness).
                        
                        is_slot_valid = True
                        
                        # Check all relevant batches (assuming electives might span batches, 
                        # but usually Elective Group is for specific batches. 
                        # Current implementation assumes single batch generation mostly, 
                        # but self.batches is list.
                        
                        for batch in self.batches:
                            assignments = self.batch_grids[batch.id].get_assignment(day, period)
                            if assignments:
                                # It's a list now
                                for existing in assignments:
                                    # Check strict types
                                    if existing.get('priority') != 2.5: 
                                        # Core/Lab/Special occupies this slot
                                        is_slot_valid = False
                                        break
                                    
                                    # It is an elective. Check Basket ID
                                    # We need to store basket_id in assignment for this check to work easily
                                    existing_basket = existing.get('basket_id')
                                    if existing_basket and existing_basket in basket_conflicts[basket_id]:
                                        is_slot_valid = False
                                        break
                                    
                                    # Also prevent same basket twice in same slot (redundant but safe)
                                    if existing_basket == basket_id:
                                        is_slot_valid = False
                                        break
                                        
                            if not is_slot_valid: break
                        
                        if not is_slot_valid: continue
                        
                        # 2. Check Teacher & Room Availability for ALL subjects in basket
                        # We need to find a valid (Teacher, Room) pair for EVERY subject.
                        # If we can't find resources for even one subject, this slot is invalid for the basket.
                        
                        subject_assignments = []
                        used_room_ids = set()
                        
                        for subject in subjects:
                            # Find Teacher
                            teacher = self._find_teacher_for_subject(subject, day, period)
                            if not teacher:
                                is_slot_valid = False
                                break
                            
                            # Find Room
                            room = self._find_free_room(day, period, exclude_ids=used_room_ids)
                            if not room:
                                is_slot_valid = False
                                break
                            used_room_ids.add(room.id)
                                
                            subject_assignments.append({
                                'subject': subject,
                                'teacher': teacher,
                                'room': room
                            })
                            
                        if not is_slot_valid: continue
                        
                        # 3. Success! We found a slot where all subjects can run
                        found_slot = (day, period, subject_assignments)
                        break
                
                if found_slot:
                    day, period, assignments_list = found_slot
                    
                    # Apply assignments
                    for task in assignments_list:
                        sub = task['subject']
                        tea = task['teacher']
                        roo = task['room']
                        
                        final_assignment = {
                            'subject': sub,
                            'teacher': tea,
                            'room': roo,
                            'is_lab': False,
                            'is_special': False,
                            'is_elective': True,
                            'basket_id': basket_id,
                            'priority': 2.5
                        }
                        
                        # Assign to ALL batches (elective applies to all)
                        for batch in self.batches:
                            self.batch_grids[batch.id].assign(day, period, final_assignment)
                            
                        # Assign to Teacher
                        self.teacher_grids[tea.id].assign(day, period, final_assignment)
                        
                        # Assign to Room
                        if roo.id not in self.room_grids:
                             self.room_grids[roo.id] = TimetableGrid(roo.id, 'ROOM', self.working_days, self.lectures_per_day)
                        self.room_grids[roo.id].assign(day, period, final_assignment)
                        
                        # Track Workload
                        self.workload_tracker[tea.id] += 1
                        self.daily_workload_tracker[tea.id][day] += 1
                    
                    hours_assigned += 1
                    basket_slots[basket_id].add((day, period))
            
            if hours_assigned < hours_needed:
                print(f"      ⚠️ Could not fully schedule Basket {basket_id} ({hours_assigned}/{hours_needed})")
                self.constraints.mark_unfulfilled('elective_basket', str(basket_id), f"Only {hours_assigned}/{hours_needed} slots found")
            else:
                 self.constraints.mark_fulfilled('elective_basket', str(basket_id))
    
    def _fill_regular_classes(self):
        """Priority 3: Fill regular lectures (MAX 2 classes per subject per day)"""
        # Filter out Labs AND Electives (handled separately)
        regular_subjects = [s for s in self.subjects if not s.is_lab and not s.is_elective]
        
        # Track classes per subject per day (Moved to instance variable self.subject_classes_per_day)
        # subject_classes_per_day = defaultdict(lambda: defaultdict(lambda: defaultdict(int)))
        
        for subject in regular_subjects:
            hours_needed = subject.credits or 3
            
            for batch in self.batches:
                hours_assigned = 0
                
                while hours_assigned < hours_needed:
                    # Find BEST available slot with constraint and scoring
                    slot = self._find_best_slot(
                        batch.id, subject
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
                            
                            # Mark room as occupied
                            if room.id not in self.room_grids:
                                self.room_grids[room.id] = TimetableGrid(room.id, 'ROOM', self.working_days, self.lectures_per_day)
                            self.room_grids[room.id].assign(day, lecture_num, assignment)
                            
                            # Track Workload
                            self.workload_tracker[teacher.id] += 1
                            self.daily_workload_tracker[teacher.id][day] += 1
                            
                            # Track subject classes for this day
                            self.subject_classes_per_day[batch.id][day][subject.id] += 1
                            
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
    
    def _find_teacher_for_subject(self, subject: Subject, day=None, period=None) -> Optional[Faculty]:
        """Find an available teacher who can teach this subject and fits workload constraints"""
        # Check FacultySubject relations
        faculty_subjects = list(FacultySubject.objects.filter(
            subject=subject,
            faculty__in=self.teachers
        ).select_related('faculty'))
        
        # Also check legacy 'subject' field on Faculty model (for imported data)
        potential_teachers = [t for t in self.teachers if t.subject and t.subject.strip().lower() == subject.name.strip().lower()]
        
        # Combine candidates (avoid duplicates)
        candidates_set = {fs.faculty for fs in faculty_subjects}
        for teacher in potential_teachers:
            if teacher not in candidates_set:
                candidates_set.add(teacher)
        
        # Sort by current workload (Least Loaded First) to balance load
        candidates = []
        for teacher in candidates_set:
            # 1. Strict Availability Check (if period provided)
            if day and period:
                if self.teacher_grids[teacher.id].is_occupied(day, period): continue
                if teacher.id in self.global_busy_list['teacher'][day][period]: continue

            current_load = self.workload_tracker[teacher.id]
            max_load = self.MAX_WORKLOAD.get(teacher.rank, self.MAX_WORKLOAD['default'])
            
            # Check Weekly Limit
            if current_load >= max_load:
                continue
                
            # Check Daily Limit (if day is provided)
            if day:
                daily_load = self.daily_workload_tracker[teacher.id][day]
                if daily_load >= (self.lectures_per_day - 1):
                    continue
            
            candidates.append((teacher, current_load))
            
        # Sort by load ascending
        candidates.sort(key=lambda x: x[1])
        
        if candidates:
            return candidates[0][0]
        
        return None

    def _find_free_room(self, day, period, exclude_ids=None):
        """Find ANY free room (Lecture type) for a specific slot"""
        # Load rooms if not loaded (optimization: should be in _load_data, but lazy load here)
        if not hasattr(self, '_lecture_rooms'):
            self._lecture_rooms = list(Room.objects.filter(room_type='Lecture'))
            import random
            random.shuffle(self._lecture_rooms)
            
        for room in self._lecture_rooms:
            # Check Excluded
            if exclude_ids and room.id in exclude_ids: continue
            
            # Check Global
            if room.id in self.global_busy_list['room'][day][period]: continue
            
            # Check Grid
            # Lazy init grid if missing
            if room.id not in self.room_grids:
                 self.room_grids[room.id] = TimetableGrid(room.id, 'ROOM', self.working_days, self.lectures_per_day)
                 
            if self.room_grids[room.id].is_occupied(day, period): continue
            
            return room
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
                # Check Local Grid
                if lab_grid.is_occupied(day, start_lecture + i):
                    all_free = False
                    break
                # Check Global Dynamic List
                if lab.id in self.global_busy_list['room'][day][start_lecture + i]:
                    all_free = False
                    break
            
            if all_free:
                return lab
        
        return None
    
    def _calculate_slot_score(self, day, lecture_num, teacher, room, batch_id):
        """Calculate score for a slot based on optimization strategy"""
        score = 100  # Base score
        
        # Strategy: TEACHER_PREF (Prioritize mid-day slots 2, 3, 4)
        if self.optimization_strategy == 'TEACHER_PREF':
            if lecture_num in [2, 3, 4]:
                score += 30
            elif lecture_num == 1 or lecture_num == self.lectures_per_day:
                score -= 10
        
        # Strategy: MIN_DISTANCE (Mock: Bonus for same room as previous class)
        if self.optimization_strategy == 'MIN_DISTANCE':
            # Check teacher's previous slot
            prev_slot = lecture_num - 1
            if prev_slot > 0:
                teacher_grid = self.teacher_grids.get(teacher.id)
                if teacher_grid and teacher_grid.is_occupied(day, prev_slot):
                    score += 10
        
        # Strategy: PEAK_BALANCING (Avoid globally busy slots)
        if self.optimization_strategy == 'PEAK_BALANCING':
            if lecture_num == 3 or lecture_num == 4:
                score -= 10
        
        # General Fairness: Penalty if teacher already has many classes this day
        teacher_grid = self.teacher_grids.get(teacher.id)
        if teacher_grid:
            daily_load = 0
            for i in range(1, self.lectures_per_day + 1):
                if teacher_grid.is_occupied(day, i):
                    daily_load += 1
            if daily_load > 2:
                score -= 20
        
        # Random noise for variation
        import random
        if self.randomize:
            score += random.randint(-15, 15)
            
        return score

    def _find_best_slot(self, batch_id: int, subject: Subject) -> Optional[Tuple]:
        """Find BEST available slot based on scoring (replaces First Fit)"""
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
        if not lecture_rooms:
            return None
            
        best_slot = None
        best_score = -float('inf')
        
        # Scan ALL slots to find the best one
        for day in self.working_days:
            # CONSTRAINT: Max 2 classes of same subject per day
            if self.subject_classes_per_day[batch_id][day][subject.id] >= 2:
                continue
            
            for lecture_num in range(1, self.lectures_per_day + 1):
                # Check batch grid
                if batch_grid.is_occupied(day, lecture_num):
                    continue
                
                # Check teacher grid
                if teacher_grid and teacher_grid.is_occupied(day, lecture_num):
                    continue
                    
                # Check Global Dynamic List (Teacher)
                if teacher.id in self.global_busy_list['teacher'][day][lecture_num]:
                    continue
                
                # Find free room
                selected_room = None
                for room in lecture_rooms:
                    # Check Global Dynamic List (Room)
                    if room.id in self.global_busy_list['room'][day][lecture_num]:
                        continue

                    # Check if room is occupied in our local room_grids
                    # We need to ensure we have room_grids initialized for all rooms, not just labs
                    if room.id not in self.room_grids:
                        # Lazy initialization if not present (though should be done in _initialize_grids)
                        self.room_grids[room.id] = TimetableGrid(room.id, 'ROOM', self.working_days, self.lectures_per_day)
                        
                    if not self.room_grids[room.id].is_occupied(day, lecture_num):
                        selected_room = room
                        break
                
                if selected_room:
                    # Calculate score
                    score = self._calculate_slot_score(day, lecture_num, teacher, selected_room, batch_id)
                    
                    if score > best_score:
                        best_score = score
                        best_slot = (day, lecture_num, teacher, selected_room)
        
        return best_slot
    
    def _fill_empty_slots(self):
        """Fill any remaining empty slots to ensure no gaps (Priority 4)"""
        # Aggressively fill gaps with ANY subject that fits hard constraints
        for batch in self.batches:
            batch_grid = self.batch_grids[batch.id]
            
            for day in self.working_days:
                for lecture_num in range(1, self.lectures_per_day + 1):
                    # Skip if already occupied or recess
                    if batch_grid.is_occupied(day, lecture_num):
                        continue
                        
                    # Try to find ANY subject
                    # Sort subjects by "least assigned" to balance load? 
                    # Or just random shuffle to avoid bias
                    subjects_pool = list(self.subjects)
                    if self.randomize:
                        import random
                        random.shuffle(subjects_pool)
                        
                    filled = False
                    for subject in subjects_pool:
                        if subject.is_lab: continue # Don't fill single slots with labs
                        
                        # CONSTRAINT: Max 2 classes of same subject per day (Fix for "minor mistake")
                        if self.subject_classes_per_day[batch.id][day][subject.id] >= 2:
                            continue
                        
                        teacher = self._find_teacher_for_subject(subject)
                        if not teacher: continue
                        
                        teacher_grid = self.teacher_grids.get(teacher.id)
                        if teacher_grid and teacher_grid.is_occupied(day, lecture_num):
                            continue
                            
                        # Check Global Dynamic List (Teacher)
                        if teacher.id in self.global_busy_list['teacher'][day][lecture_num]:
                            continue
                            
                        # Find room
                        lecture_rooms = list(Room.objects.filter(room_type='Lecture'))
                        selected_room = None
                        for room in lecture_rooms:
                            # Check Global Dynamic List (Room)
                            if room.id in self.global_busy_list['room'][day][lecture_num]:
                                continue
                                
                            if room.id not in self.room_grids:
                                self.room_grids[room.id] = TimetableGrid(room.id, 'ROOM', self.working_days, self.lectures_per_day)
                            if not self.room_grids[room.id].is_occupied(day, lecture_num):
                                selected_room = room
                                break
                        
                        if selected_room:
                            # Assign
                            assignment = {
                                'subject': subject,
                                'teacher': teacher,
                                'room': selected_room,
                                'is_lab': False,
                                'is_special': False,
                                'priority': 4 # Gap filler
                            }
                            
                            try:
                                batch_grid.assign(day, lecture_num, assignment)
                                teacher_grid.assign(day, lecture_num, assignment)
                                self.room_grids[selected_room.id].assign(day, lecture_num, assignment)
                                
                                # Track Workload
                                self.workload_tracker[teacher.id] += 1
                                self.daily_workload_tracker[teacher.id][day] += 1
                                
                                # Track subject classes for this day
                                self.subject_classes_per_day[batch.id][day][subject.id] += 1
                                
                                self.constraints.mark_fulfilled('gap_fill', f'{subject.name}_{batch.code}')
                                filled = True
                                break
                            except CellAlreadyOccupiedError:
                                continue
                    
                    if not filled:
                        self.constraints.mark_unfulfilled('gap_fill', f'{batch.code}_{day}_{lecture_num}', 'No subject/teacher/room available')

    def _save_timetables(self) -> List[Timetable]:
        """Save generated grids to database"""
        saved_timetables = []
        
        for batch in self.batches:
            timetable = Timetable.objects.create(
                batch=batch,
                semester=self.semester,
                status='DRAFT',
                title=f"Generated Timetable - {batch.code}",
                owner=self.owner
            )
            
            batch_grid = self.batch_grids[batch.id]
            
            for (day, period), assignment in batch_grid.grid.items():
                if not assignment:
                    continue
                    
                if assignment.get('is_recess'):
                    continue
                    
                TimetableCell.objects.create(
                    timetable=timetable,
                    day=day,
                    period=period,
                    subject=assignment['subject'],
                    faculty=assignment['teacher'],
                    room=assignment['room'],
                    is_lab=assignment.get('is_lab', False),
                    is_elective=assignment.get('is_elective', False),
                    is_break=False
                )
            
            saved_timetables.append(timetable)
            
        return saved_timetables

    def _get_conflict_suggestions(self):
        return ["Add more rooms", "Hire more teachers", "Reduce batch size"]

    def _save_constraint_report(self, timetable, report_data):
        if not timetable:
            return None
        return GenerationConstraintReport.objects.create(
            timetable=timetable,
            total_constraints=report_data['total_constraints'],
            fulfilled_constraints=report_data['fulfilled'],
            fulfillment_percentage=report_data['fulfillment_percentage'],
            general_conflicts=report_data['details']  # Store details in general_conflicts
        )

    def _get_improvement_suggestions(self, report):
        return ["Check teacher availability", "Add more labs"]
