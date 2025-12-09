"""
Enhanced Timetable Generator using CSP + Backtracking
Production-ready scheduler with workload balancing and intelligent conflict resolution
"""
import random
from typing import List, Dict, Tuple, Optional, Set
from dataclasses import dataclass
from collections import defaultdict
from django.db import transaction
from django.db.models import Q, Count, Sum

from batches.models import Batch
from subjects.models import Subject
from rooms.models import Room
from faculty.models import Faculty, FacultySubject, FacultyAvailability, FacultyWorkloadConstraints
from curriculum.models import Curriculum, ElectiveGroup, ElectiveOption
from .models import Timetable, TimetableCell, TimetableVersion, TimetableChangeLog


# Constants
DAYS = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri']
PERIODS = [1, 2, 3, 4, 5, 6]


@dataclass
class SlotAssignment:
    """Represents a potential slot assignment"""
    day: str
    period: int
    faculty: Faculty
    room: Room
    score: float = 0.0


@dataclass
class SubjectRequirement:
    """Represents a subject's scheduling requirements"""
    subject: Subject
    hours_per_week: int
    requires_lab: bool
    lab_hours: int = 0
    is_elective: bool = False
    basket_id: Optional[int] = None  # Added for parallel scheduling
    priority: int = 0


class TimetableGenerationError(Exception):
    """Custom exception for timetable generation errors"""
    def __init__(self, message, suggestions=None, debug_info=None):
        super().__init__(message)
        self.suggestions = suggestions or []
        self.debug_info = debug_info or {}


class EnhancedTimetableGenerator:
    """
    Production-ready timetable generator using CSP + Backtracking
    
    Algorithm phases:
    1. Preprocessing: Load resources, build constraints, calculate domains
    2. Greedy Assignment: Assign subjects using scoring function
    3. Backtracking: Resolve conflicts through intelligent backtracking
    4. Optimization: Balance workload, minimize gaps, distribute subjects
    5. Validation: Comprehensive conflict detection and quality scoring
    """
    
    def __init__(self, batch: Batch, semester: int, config: dict, owner):
        self.batch = batch
        self.semester = semester
        self.config = config
        self.owner = owner
        
        # Core data
        self.subjects: List[SubjectRequirement] = []
        self.faculty: List[Faculty] = []
        self.rooms: List[Room] = []
        self.slots: List[Tuple[str, int]] = []
        
        # Tracking structures
        self.faculty_schedule: Dict[int, Dict[Tuple[str, int], int]] = defaultdict(dict)
        self.room_schedule: Dict[int, Dict[Tuple[str, int], int]] = defaultdict(dict)
        self.batch_schedule: Dict[Tuple[str, int], int] = {}
        
        # Workload tracking
        self.faculty_hours: Dict[int, int] = defaultdict(int)
        self.subject_hours: Dict[int, int] = defaultdict(int)
        
        # Assignment tracking
        self.cells: List[TimetableCell] = []
        self.assignment_stack: List[Tuple] = []
        self.failed_subjects: List[SubjectRequirement] = []
        
        # Domain storage (valid slots for each subject)
        self.domains: Dict[int, List[SlotAssignment]] = {}
        
        # Constraints
        self.faculty_constraints: Dict[int, FacultyWorkloadConstraints] = {}
        self.faculty_availability: Dict[int, Dict[Tuple[str, int], str]] = defaultdict(dict)
        
        # Results
        self.timetable: Optional[Timetable] = None
        self.conflicts: List = []
        self.warnings: List = []
        
        # Special classes (priority filling)
        self.special_classes: List[dict] = []
        
        # Random seed for reproducibility
        random_seed = config.get('random_seed', 42)
        random.seed(random_seed)
    
    # ========== PHASE 1: PREPROCESSING ==========
    
    def preprocess(self):
        """Load and prepare all data"""
        print("🔄 Phase 1: Preprocessing...")
        
        # 1. Generate time slots
        self.slots = self._generate_slots()
        
        # 2. Load resources
        self._load_faculty()
        self._load_rooms()
        self._load_subjects()
        
        # 3. Load constraints
        self._load_faculty_constraints()
        self._load_faculty_availability()
        
        # 4. Validate prerequisites
        self._validate_prerequisites()
        
        # 5. Prioritize subjects
        self.subjects = self._prioritize_subjects(self.subjects)
        
        # 6. Calculate domains
        for subject_req in self.subjects:
            self.domains[subject_req.subject.id] = self._calculate_domain(subject_req)
            
        # 7. Load global occupancy (Approved Timetables)
        self._load_global_occupancy()
        
        print(f"✓ Loaded {len(self.faculty)} faculty, {len(self.rooms)} rooms, {len(self.subjects)} subjects")
    
    def _load_global_occupancy(self):
        """Load occupancy from other APPROVED/ACTIVE timetables"""
        # Initialize global trackers
        self.global_room_occupancy = defaultdict(set)
        self.global_faculty_occupancy = defaultdict(set)
        
        # Fetch approved cells from OTHER batches
        approved_cells = TimetableCell.objects.filter(
            timetable__status__in=['APPROVED', 'ACTIVE']
        ).exclude(timetable__batch=self.batch).select_related('timetable', 'room', 'faculty')
        
        count = 0
        for cell in approved_cells:
            key = (cell.day, cell.period)
            
            if cell.room_id:
                self.global_room_occupancy[cell.room_id].add(key)
            
            if cell.faculty_id:
                self.global_faculty_occupancy[cell.faculty_id].add(key)
            count += 1
            
        print(f"   🔒 Locked {count} global slots from existing timetables")
    
    def _generate_slots(self) -> List[Tuple[str, int]]:
        """Generate all possible time slots based on configuration"""
        slots = []
        working_days = self.config.get('working_days', DAYS)
        
        # Generate slots for each working day and period
        for day in working_days:
            for period in PERIODS:
                slots.append((day, period))
        
        return slots
    
    def _load_faculty(self):
        """Load faculty for this department"""
        department_id = self.batch.department_id
        
        if department_id:
            self.faculty = list(Faculty.objects.filter(
                department_id=department_id
            ).select_related('department', 'user'))
        else:
            self.faculty = list(Faculty.objects.all())
        
        if not self.faculty:
            raise TimetableGenerationError(
                "No faculty found for this department",
                suggestions=["Add faculty members in the onboarding process"]
            )
    
    def _load_rooms(self):
        """Load rooms for this department"""
        department_id = self.batch.department_id
        
        if department_id:
            # Get department rooms and shared rooms (null department = shared)
            self.rooms = list(Room.objects.filter(
                Q(department_id=department_id) | Q(department__isnull=True)
            ).select_related('department', 'university'))
        else:
            self.rooms = list(Room.objects.all())
        
        if not self.rooms:
            raise TimetableGenerationError(
                "No rooms found for this department",
                suggestions=["Add classrooms and labs in the onboarding process"]
            )
    
    def _load_subjects(self):
        """Load subjects from curriculum"""
        # Get subjects for this batch's course, year, and semester
        if self.batch.course_id:
            # Normalize absolute semester (1-8) to relative semester (1-2)
            # Sem 1, 3, 5, 7 -> 1 (Odd)
            # Sem 2, 4, 6, 8 -> 2 (Even)
            semester_relative = 1 if self.semester % 2 != 0 else 2
            
            curriculum_entries = Curriculum.objects.filter(
                course_id=self.batch.course_id,
                year=self.batch.year,
                semester=semester_relative
            ).select_related('subject')
            
            # DEBUG-LOG
            print(f"   🔍 Searching Curriculum: Year {self.batch.year}, Sem {semester_relative} (Abs: {self.semester}) -> Found {curriculum_entries.count()}")
            
            for entry in curriculum_entries:
                subject_req = SubjectRequirement(
                    subject=entry.subject,
                    hours_per_week=entry.credits,  # Assume 1 credit = 1 hour
                    requires_lab=hasattr(entry.subject, 'requires_lab') and entry.subject.requires_lab,
                    lab_hours=getattr(entry.subject, 'lab_hours', 0),
                    is_elective=not entry.is_core,
                    basket_id=entry.subject.basket_id if not entry.is_core else None,
                    priority=0  # Will be calculated later
                )
                self.subjects.append(subject_req)
        
        if not self.subjects:
            raise TimetableGenerationError(
                "No subjects found in curriculum",
                suggestions=[
                    "Add curriculum entries for this course/year/semester",
                    "Complete the onboarding process"
                ]
            )
    
    def _load_faculty_constraints(self):
        """Load faculty workload constraints"""
        for faculty in self.faculty:
            try:
                constraints = FacultyWorkloadConstraints.objects.get(faculty=faculty)
                self.faculty_constraints[faculty.id] = constraints
            except FacultyWorkloadConstraints.DoesNotExist:
                # Create default constraints
                constraints = FacultyWorkloadConstraints.objects.create(
                    faculty=faculty,
                    min_hours_per_week=12,
                    max_hours_per_week=18,
                    preferred_hours_per_week=15
                )
                self.faculty_constraints[faculty.id] = constraints
    
    def _load_faculty_availability(self):
        """Load faculty availability matrix"""
        availability_entries = FacultyAvailability.objects.filter(
            faculty__in=self.faculty
        )
        
        for entry in availability_entries:
            key = (entry.day, entry.period)
            self.faculty_availability[entry.faculty_id][key] = entry.status
    
    def _validate_prerequisites(self):
        """Validate that all prerequisites are met"""
        errors = []
        
        # Check faculty-subject mapping
        for subject_req in self.subjects:
            faculty_count = FacultySubject.objects.filter(
                subject=subject_req.subject,
                faculty__in=self.faculty
            ).count()
            
            if faculty_count == 0:
                errors.append(f"No faculty assigned to teach '{subject_req.subject.name}'")
        
        # Check room capacity
        max_batch_size = self.batch.student_count
        suitable_rooms = [r for r in self.rooms if r.capacity >= max_batch_size]
        
        if not suitable_rooms:
            errors.append(f"No rooms with capacity >= {max_batch_size} (batch size)")
        
        if errors:
            raise TimetableGenerationError(
                "Prerequisites not met:\n" + "\n".join(errors),
                suggestions=[
                    "Complete faculty-subject mapping",
                    "Add rooms with sufficient capacity",
                    "Reduce batch size or split into sections"
                ]
            )
    
    def _prioritize_subjects(self, subjects: List[SubjectRequirement]) -> List[SubjectRequirement]:
        """
        Priority order:
        1. Labs (need consecutive periods)
        2. High-credit courses (harder to schedule)
        3. Courses with fewer faculty options
        4. Electives (need parallel scheduling)
        5. Regular lectures
        """
        def priority_score(subject_req: SubjectRequirement) -> int:
            score = 0
            
            # Labs get highest priority
            if subject_req.requires_lab:
                score += 1000
            
            # High-credit courses
            score += subject_req.hours_per_week * 100
            
            # Courses with fewer faculty options
            faculty_count = FacultySubject.objects.filter(
                subject=subject_req.subject
            ).count()
            score += (10 - min(faculty_count, 10)) * 10
            
            # Electives
            if subject_req.is_elective:
                score += 50
            
            subject_req.priority = score
            return score
        
        return sorted(subjects, key=priority_score, reverse=True)
    
    def _calculate_domain(self, subject_req: SubjectRequirement) -> List[SlotAssignment]:
        """
        Calculate all valid slot assignments for a subject
        Returns: List of SlotAssignment objects
        """
        valid_assignments = []
        
        # Get faculty who can teach this subject
        faculty_options = self._get_faculty_for_subject(subject_req.subject)
        
        # Get suitable rooms
        room_options = self._get_rooms_for_subject(subject_req)
        
        # For each slot
        for day, period in self.slots:
            # For labs, check consecutive periods
            if subject_req.requires_lab and subject_req.lab_hours > 1:
                if not self._has_consecutive_periods_available(day, period, subject_req.lab_hours):
                    continue
            
            # For each faculty-room combination
            for faculty in faculty_options:
                # Check faculty availability
                if not self._is_faculty_available(faculty, day, period):
                    continue
                
                for room in room_options:
                    # Check room capacity
                    if room.capacity < self.batch.student_count:
                        continue
                    
                    # Create slot assignment
                    assignment = SlotAssignment(
                        day=day,
                        period=period,
                        faculty=faculty,
                        room=room,
                        score=0.0  # Will be calculated later
                    )
                    valid_assignments.append(assignment)
        
        return valid_assignments
    
    def _get_faculty_for_subject(self, subject: Subject) -> List[Faculty]:
        """Get faculty who can teach a subject"""
        faculty_ids = FacultySubject.objects.filter(
            subject=subject,
            faculty__in=self.faculty
        ).values_list('faculty_id', flat=True)
        
        return [f for f in self.faculty if f.id in faculty_ids]
    
    def _get_rooms_for_subject(self, subject_req: SubjectRequirement) -> List[Room]:
        """Get suitable rooms for a subject"""
        if subject_req.requires_lab:
            # Need lab rooms
            return [r for r in self.rooms if r.room_type == 'Lab']
        else:
            # Regular classrooms or lecture halls
            return [r for r in self.rooms if r.room_type in ['Lecture', 'Classroom']]
    
    def _has_consecutive_periods_available(self, day: str, start_period: int, num_periods: int) -> bool:
        """Check if consecutive periods are available"""
        break_periods = self.config.get('break_periods', [])
        
        for i in range(num_periods):
            period = start_period + i
            if period > max(PERIODS):
                return False
            if period in break_periods:
                return False
            if (day, period) not in self.slots:
                return False
        
        return True
    
    def _is_faculty_available(self, faculty: Faculty, day: str, period: int) -> bool:
        """Check if faculty is available at this time"""
        key = (day, period)
        
        # Check availability matrix
        if key in self.faculty_availability.get(faculty.id, {}):
            status = self.faculty_availability[faculty.id][key]
            if status == 'unavailable':
                return False
        
        # Check if already scheduled
        if key in self.faculty_schedule.get(faculty.id, {}):
            return False
        
        # Check workload constraints
        constraints = self.faculty_constraints.get(faculty.id)
        if constraints:
            if constraints.on_leave:
                return False
            
            current_hours = self.faculty_hours[faculty.id]
            if current_hours >= constraints.max_hours_per_week:
                return False
        
        return True
    
    # ========== PHASE 2: GREEDY ASSIGNMENT ==========
    
    def greedy_assign(self):
        """Assign subjects to slots using greedy heuristic"""
        print("🔄 Phase 2: Greedy Assignment...")
        
        # PRIORITY: Fill special classes first
        if self.special_classes:
            print(f"   ⭐ Assigning {len(self.special_classes)} special/priority classes first...")
            print(f"   ⭐ Assigning {len(self.special_classes)} special/priority classes first...")
            self._assign_special_classes()
        
        # PRIORITY: Assign Elective Groups (Parallel Scheduling)
        print("   🧩 Assigning elective groups parallelly...")
        self._assign_elective_groups()
        
        for subject_req in self.subjects:
            # Check if already assigned (e.g. by parallel logic)
            current_assigned = sum(1 for c in self.cells if c.subject.id == subject_req.subject.id)
            hours_needed = subject_req.hours_per_week
            
            if current_assigned >= hours_needed:
                continue

            hours_assigned = current_assigned
            
            while hours_assigned < hours_needed:
                # Find best slot for this subject
                best_slot = self._find_best_slot(subject_req)
                
                if best_slot is None:
                    # No valid slot found - will need backtracking
                    self.failed_subjects.append(subject_req)
                    print(f"⚠️  Could not assign all hours for {subject_req.subject.name}")
                    break
                
                # Handle labs (consecutive periods)
                if subject_req.requires_lab and hours_assigned == 0 and subject_req.lab_hours > 1:
                    periods_to_assign = subject_req.lab_hours
                else:
                    periods_to_assign = 1
                
                # Make assignment
                for i in range(periods_to_assign):
                    period = best_slot.period + i
                    self._assign_slot(
                        subject_req.subject,
                        best_slot.day,
                        period,
                        best_slot.faculty,
                        best_slot.room
                    )
                    hours_assigned += 1
                
                # Update domains (constraint propagation)
                self._propagate_constraints(subject_req, best_slot)
        
        print(f"✓ Assigned {len(self.cells)} classes")
        if self.failed_subjects:
            print(f"⚠️  {len(self.failed_subjects)} subjects need backtracking")
    
    def _assign_special_classes(self):
        """
        Assign special/priority classes first
        Format of special_classes:
        [
            {
                'subject_id': 123,
                'faculty_id': 456,
                'room_id': 789,
                'day': 'Mon',
                'period': 2,
                'is_lab': False
            },
            ...
        ]
        """
        for special in self.special_classes:
            try:
                subject = Subject.objects.get(id=special['subject_id'])
                faculty = Faculty.objects.get(id=special['faculty_id'])
                room = Room.objects.get(id=special['room_id'])
                day = special['day']
                period = special['period']
                
                # Check if slot is available
                if self._is_slot_available(day, period, faculty, room):
                    self._assign_slot(subject, day, period, faculty, room)
                    print(f"   ✓ Assigned special class: {subject.name} on {day} P{period}")
                else:
                    print(f"   ⚠️  Special class slot not available: {subject.name} on {day} P{period}")
                    self.warnings.append(f"Special class conflict: {subject.name} on {day} P{period}")
            
            except Exception as e:
                print(f"   ❌ Error assigning special class: {str(e)}")
                self.warnings.append(f"Special class error: {str(e)}")

    def _assign_elective_groups(self):
        """
        Group electives by basket_id and schedule them in parallel slots.
        """
        # Group subjects by basket_id
        baskets: Dict[int, List[SubjectRequirement]] = defaultdict(list)
        for sub in self.subjects:
            if sub.is_elective and sub.basket_id:
                baskets[sub.basket_id].append(sub)
        
        assigned_subjects = set()

        for basket_id, group_subjects in baskets.items():
            if not group_subjects:
                continue
                
            print(f"   Basket {basket_id}: Scheduling {len(group_subjects)} subjects in parallel")
            
            # Sort group by difficulty (e.g. constraints) if needed, but here treat as whole
            # Try to find common slots for ALL subjects in basket
            # We need 'hours_per_week' slots (assuming all electives in basket have same credits)
            
            hours_needed = max(s.hours_per_week for s in group_subjects) # Usually same
            hours_assigned = 0
            
            # We iterate slots and check if VALID for ALL subjects
            # This is strict. If no common slot, we might fail.
            
            # Simple heuristic: Try all slots, score them for the group
            valid_group_slots = []
            
            for day, period in self.slots:
                # Check if slot is available for ALL subjects in group
                # (i.e. Faculty free, Room free for EACH subject)
                
                # Check 1: Is slot blocked for this batch? 
                # Electives run parallel, so they SHARE the batch slot.
                # So we check if the batch slot is FREE (no Core subject scheduled).
                # Note: Once we schedule ONE elective, the batch slot is 'occupied' by that elective ID.
                # But parallel electives share it.
                # Logic: If batch_schedule has 'Elective Basket X', it's allowed.
                # But currently batch_schedule maps (day, period) -> subject_id.
                # It doesn't support list.
                # However, for checking avail, we just need to ensure NO CORE subject is there.
                
                if (day, period) in self.batch_schedule:
                    # Slot taken. Is it taken by a subject from THIS basket?
                    # Since we assign sequentially, this check is tricky.
                    # We are finding a NEW slot. So slot must be empty for batch.
                    continue
                
                # Check specific constraints for each subject
                all_possible = True
                
                # We need to pair each subject with its faculty/room for this slot
                # A subject might have multiple faculty options. We need ONE valid combination for the whole group.
                
                group_assignments = [] # List of (subject, faculty, room)
                
                # Iterate each subject in group (Best Effort)
                current_slot_assignments = []
                
                for subject_req in group_subjects:
                    # Find valid faculty/room for this subject at this slot
                    domain = self.domains.get(subject_req.subject.id, [])
                    slot_options = [d for d in domain if d.day == day and d.period == period]
                    
                    found_combo = None
                    for opt in slot_options:
                        # Check dynamic availability (live check)
                        if self._is_slot_available(day, period, opt.faculty, opt.room):
                            # Temporary check against current group_assignments to avoid resource collision WITHIN group
                            conflict_internal = False
                            for _, f_assigned, r_assigned in current_slot_assignments:
                                if opt.faculty == f_assigned or opt.room == r_assigned:
                                    conflict_internal = True
                                    break
                            
                            if not conflict_internal:
                                found_combo = (subject_req.subject, opt.faculty, opt.room)
                                break
                    
                    if found_combo:
                        current_slot_assignments.append(found_combo)
                
                # If we found at least 1 subject, consider this a candidate slot
                if len(current_slot_assignments) > 0:
                     valid_group_slots.append({
                         'day': day, 
                         'period': period, 
                         'assignments': current_slot_assignments,
                         'count': len(current_slot_assignments)
                     })
            
            # Sort valid slots by how many subjects fit (Descending)
            valid_group_slots.sort(key=lambda x: x['count'], reverse=True)

            if len(valid_group_slots) >= hours_needed:
                chosen_slots = valid_group_slots[:hours_needed]
                
                for slot in chosen_slots:
                    day_s = slot['day']
                    period_s = slot['period']
                    print(f"      -> Locking Parallel Slot: {day_s} P{period_s} (Assigned: {slot['count']})")
                    
                    for sub_obj, fac_obj, room_obj in slot['assignments']:
                        self._assign_slot(sub_obj, day_s, period_s, fac_obj, room_obj)
            else:
                print(f"   ⚠️ Could not find {hours_needed} parallel slots for Basket {basket_id}. Available: {len(valid_group_slots)}")
                self.warnings.append(f"Basket {basket_id} (Parallel): Not enough common slots found.")
    def _find_best_slot(self, subject_req: SubjectRequirement) -> Optional[SlotAssignment]:
        """Find the best slot for a subject using scoring function"""
        valid_slots = []
        
        # Get valid slots from domain
        for assignment in self.domains.get(subject_req.subject.id, []):
            # Check if slot is still available
            if self._is_slot_available(assignment.day, assignment.period, assignment.faculty, assignment.room):
                # Calculate score
                assignment.score = self._score_slot(subject_req, assignment)
                valid_slots.append(assignment)
        
        if not valid_slots:
            return None
        
        # Return highest scoring slot
        return max(valid_slots, key=lambda x: x.score)
    
    def _is_slot_available(self, day: str, period: int, faculty: Faculty, room: Room) -> bool:
        """Check if a slot is available for assignment"""
        key = (day, period)
        
        # Check if batch already has class at this time
        if key in self.batch_schedule:
            return False
        
        # Check faculty availability
        if key in self.faculty_schedule.get(faculty.id, {}):
            return False
        
        # Check room availability
        if key in self.room_schedule.get(room.id, {}):
            return False
            
        # CHECK GLOBAL OCCUPANCY
        if hasattr(self, 'global_room_occupancy') and key in self.global_room_occupancy.get(room.id, set()):
            return False
            
        if hasattr(self, 'global_faculty_occupancy') and key in self.global_faculty_occupancy.get(faculty.id, set()):
            return False
        
        # NEW: Check faculty's explicit availability from database
        try:
            unavailable = FacultyAvailability.objects.filter(
                faculty=faculty,
                day=day,
                period=period,
                status='unavailable'
            ).exists()
            
            if unavailable:
                return False
        except Exception as e:
            # If availability check fails, log but don't block
            print(f"⚠️  Could not check faculty availability: {str(e)}")
        
        # NEW: Check workload constraints for the day
        try:
            constraints = FacultyWorkloadConstraints.objects.filter(faculty=faculty).first()
            if constraints:
                # Count how many hours faculty already has on this day
                day_hours = sum(
                    1 for (d, p) in self.faculty_schedule.get(faculty.id, {}).keys()
                    if d == day
                )
                
                # Check if adding this slot would exceed max hours per day
                if day_hours >= constraints.max_hours_per_day:
                    return False
                
                # Check if faculty is on leave
                if constraints.on_leave:
                    return False
                
                # Check consecutive periods constraint
                if constraints.max_consecutive_periods:
                    consecutive_count = self._count_consecutive_periods(faculty, day, period)
                    if consecutive_count >= constraints.max_consecutive_periods:
                        return False
        except Exception as e:
            print(f"⚠️  Could not check workload constraints: {str(e)}")
        
        # NEW: Check room capacity vs batch size
        try:
            if room and self.batch:
                if room.capacity < self.batch.student_count:
                    # Room too small for batch
                    return False
        except Exception as e:
            print(f"⚠️  Could not check room capacity: {str(e)}")
        
        return True
    
    def _count_consecutive_periods(self, faculty: Faculty, day: str, period: int) -> int:
        """Count how many consecutive periods faculty would have if this slot is assigned"""
        if faculty.id not in self.faculty_schedule:
            return 1
        
        faculty_days = self.faculty_schedule[faculty.id]
        periods_on_day = sorted([p for (d, p) in faculty_days.keys() if d == day])
        
        if not periods_on_day:
            return 1
        
        # Check consecutive periods around this slot
        consecutive = 1
        
        # Count backwards
        check_period = period - 1
        while check_period >= 1 and check_period in periods_on_day:
            consecutive += 1
            check_period -= 1
        
        # Count forwards
        check_period = period + 1
        while check_period <= 8 and check_period in periods_on_day:
            consecutive += 1
            check_period += 1
        
        return consecutive
    
    def _score_slot(self, subject_req: SubjectRequirement, assignment: SlotAssignment) -> float:
        """
        Scoring function for slot selection
        Higher score = better slot
        """
        score = 100.0
        day = assignment.day
        period = assignment.period
        faculty = assignment.faculty
        room = assignment.room
        
        # 1. Faculty workload balance
        constraints = self.faculty_constraints.get(faculty.id)
        if constraints:
            current_hours = self.faculty_hours[faculty.id]
            target_hours = constraints.preferred_hours_per_week
            workload_diff = abs(current_hours - target_hours)
            score -= workload_diff * 2
        
        # 2. Preferred time slots
        key = (day, period)
        if key in self.faculty_availability.get(faculty.id, {}):
            if self.faculty_availability[faculty.id][key] == 'preferred':
                score += 20
        
        # 3. Avoid first/last period for heavy subjects
        if subject_req.hours_per_week >= 4:
            if period == 1 or period == max(PERIODS):
                score -= 10
        
        # 4. Distribute subjects across week
        subject_days = self._get_days_for_subject(subject_req.subject)
        if day in subject_days:
            score -= 15  # Penalize same day
        
        # 5. Room suitability
        if subject_req.requires_lab and room.room_type == 'Lab':
            score += 15
        elif not subject_req.requires_lab and room.room_type in ['Lecture', 'Classroom']:
            score += 10
        
        # 6. Room capacity utilization (penalize near-capacity or overcapacity)
        if hasattr(self, 'batch') and self.batch and room:
            utilization = (self.batch.student_count / room.capacity) * 100
            
            if utilization > 100:
                # Overcapacity - should be blocked by _is_slot_available, but penalize heavily just in case
                score -= 1000
            elif utilization >= 90:
                # Near capacity (90-100%) - warn but allow
                score -= 20
                # Track warning
                warning_msg = f"Room {room.code} at {utilization:.0f}% capacity ({self.batch.student_count}/{room.capacity} students)"
                if warning_msg not in self.warnings:
                    self.warnings.append(warning_msg)
            elif utilization >= 75:
                # Approaching capacity (75-90%) - slight penalty
                score -= 5
            else:
                # Good utilization (\u003c75%) - slight bonus
                score += 5
        
        # 6. Minimize gaps in student schedule
        adjacent_classes = self._count_adjacent_classes(day, period)
        score += adjacent_classes * 5
        
        # 7. Faculty consecutive classes (avoid too many)
        faculty_consecutive = self._count_faculty_consecutive(faculty, day, period)
        if faculty_consecutive >= 3:
            score -= 20
        
        return score
    
    def _get_days_for_subject(self, subject: Subject) -> Set[str]:
        """Get days this subject is already scheduled"""
        days = set()
        for cell in self.cells:
            if cell.subject == subject:
                days.add(cell.day)
        return days
    
    def _count_adjacent_classes(self, day: str, period: int) -> int:
        """Count classes adjacent to this slot"""
        count = 0
        for cell in self.cells:
            if cell.day == day:
                if abs(cell.period - period) == 1:
                    count += 1
        return count
    
    def _count_faculty_consecutive(self, faculty: Faculty, day: str, period: int) -> int:
        """Count consecutive periods for faculty on this day"""
        periods_on_day = []
        for cell in self.cells:
            if cell.faculty == faculty and cell.day == day:
                periods_on_day.append(cell.period)
        
        if not periods_on_day:
            return 0
        
        periods_on_day.append(period)
        periods_on_day.sort()
        
        max_consecutive = 1
        current_consecutive = 1
        
        for i in range(1, len(periods_on_day)):
            if periods_on_day[i] == periods_on_day[i-1] + 1:
                current_consecutive += 1
                max_consecutive = max(max_consecutive, current_consecutive)
            else:
                current_consecutive = 1
        
        return max_consecutive
    
    def _assign_slot(self, subject: Subject, day: str, period: int, faculty: Faculty, room: Room):
        """Make an assignment and update all tracking structures"""
        # Create timetable cell
        cell = TimetableCell(
            timetable=self.timetable,
            day=day,
            period=period,
            subject=subject,
            faculty=faculty,
            room=room
        )
        self.cells.append(cell)
        
        # Update tracking
        key = (day, period)
        self.faculty_schedule[faculty.id][key] = subject.id
        self.room_schedule[room.id][key] = self.batch.id
        self.batch_schedule[key] = subject.id
        
        # Update workload
        self.faculty_hours[faculty.id] += 1
        self.subject_hours[subject.id] += 1
        
        # Save for backtracking
        self.assignment_stack.append((subject, day, period, faculty, room))
    
    def _propagate_constraints(self, subject_req: SubjectRequirement, assignment: SlotAssignment):
        """Update domains after assignment (constraint propagation)"""
        # Remove this slot from other subjects' domains
        day = assignment.day
        period = assignment.period
        faculty = assignment.faculty
        room = assignment.room
        
        for subj_id, domain in self.domains.items():
            if subj_id == subject_req.subject.id:
                continue
            
            # Filter out conflicting assignments
            self.domains[subj_id] = [
                a for a in domain
                if not (
                    (a.day == day and a.period == period) or
                    (a.faculty == faculty and a.day == day and a.period == period) or
                    (a.room == room and a.day == day and a.period == period)
                )
            ]
    
    # ========== PHASE 3: BACKTRACKING ==========
    
    def backtrack(self, max_iterations: int = 1000) -> bool:
        """Backtracking algorithm to resolve conflicts"""
        if not self.failed_subjects:
            return True
        
        print("🔄 Phase 3: Backtracking...")
        iterations = 0
        
        while self.failed_subjects and iterations < max_iterations:
            iterations += 1
            subject_req = self.failed_subjects.pop()
            
            # Try to find alternative slots
            success = self._backtrack_subject(subject_req)
            
            if not success:
                # Could not assign this subject
                self.failed_subjects.append(subject_req)
                print(f"⚠️  Could not schedule {subject_req.subject.name} after {iterations} iterations")
                return False
        
        print(f"✓ Backtracking complete after {iterations} iterations")
        return True
    
    def _backtrack_subject(self, subject_req: SubjectRequirement) -> bool:
        """Try to assign a failed subject by backtracking"""
        # Recalculate domain
        domain = self._calculate_domain(subject_req)
        
        for assignment in domain:
            if self._is_slot_available(assignment.day, assignment.period, assignment.faculty, assignment.room):
                # Try this assignment
                self._assign_slot(
                    subject_req.subject,
                    assignment.day,
                    assignment.period,
                    assignment.faculty,
                    assignment.room
                )
                return True
        
        return False
    
    # ========== PHASE 4: OPTIMIZATION ==========
    
    def optimize(self):
        """Apply optimization heuristics"""
        print("🔄 Phase 4: Optimization...")
        
        # 1. Balance faculty workload
        self._balance_faculty_workload()
        
        # 2. Minimize student gaps (future enhancement)
        # self._minimize_student_gaps()
        
        # 3. Distribute subjects evenly (future enhancement)
        # self._distribute_subjects()
        
        print("✓ Optimization complete")
    
    def _balance_faculty_workload(self):
        """Redistribute assignments to balance faculty workload"""
        for faculty in self.faculty:
            constraints = self.faculty_constraints.get(faculty.id)
            if not constraints:
                continue
            
            current_hours = self.faculty_hours[faculty.id]
            target_hours = constraints.preferred_hours_per_week
            
            # If significantly off target, try to redistribute
            if abs(current_hours - target_hours) > 3:
                # Future enhancement: implement redistribution logic
                pass
    
    # ========== PHASE 5: VALIDATION ==========
    
    def validate_and_detect_conflicts(self):
        """Comprehensive validation and conflict detection"""
        print("🔄 Phase 5: Validation...")
        
        from conflicts.services import ConflictDetector
        
        # Use existing conflict detector
        detector = ConflictDetector()
        conflicts = detector.detect_and_create_conflicts(self.timetable.id)
        
        self.conflicts = conflicts
        
        print(f"✓ Validation complete: {len(conflicts)} conflicts found")
        
        return conflicts
    
    # ========== MAIN GENERATION METHOD ==========
    
    @transaction.atomic
    def generate(self) -> Tuple[Timetable, List, List]:
        """
        Main generation method
        Returns: (timetable, conflicts, warnings)
        """
        try:
            print(f"\n🚀 Starting timetable generation for {self.batch.code}")
            
            # Create timetable
            title = self.config.get('title', f'Timetable - {self.batch.code} - Semester {self.semester}')
            self.timetable = Timetable.objects.create(
                title=title,
                batch=self.batch,
                owner=self.owner,
                week=self.config.get('week'),
                status='DRAFT',  # Set as draft initially
                config=self.config,  # Save generation config
                is_approved=False
            )
            
            # Phase 1: Preprocessing
            self.preprocess()
            
            # Phase 2: Greedy assignment
            self.greedy_assign()
            
            # Phase 3: Backtracking if needed
            if self.failed_subjects:
                max_iterations = self.config.get('max_iterations', 1000)
                success = self.backtrack(max_iterations)
                
                if not success:
                    raise TimetableGenerationError(
                        f"Could not schedule {len(self.failed_subjects)} subjects",
                        suggestions=[
                            "Add more faculty members",
                            "Add more classrooms",
                            "Increase periods per day",
                            "Reduce subjects per semester"
                        ],
                        debug_info={
                            'failed_subjects': [s.subject.name for s in self.failed_subjects],
                            'faculty_count': len(self.faculty),
                            'room_count': len(self.rooms)
                        }
                    )
            
            # Phase 4: Optimization
            self.optimize()
            
            # Save timetable cells
            TimetableCell.objects.bulk_create(self.cells)
            
            # Phase 5: Validation
            conflicts = self.validate_and_detect_conflicts()
            
            print(f"\n✅ Timetable generation complete!")
            print(f"   📊 Classes scheduled: {len(self.cells)}")
            print(f"   ⚠️  Conflicts: {len(conflicts)}")
            print(f"   👥 Faculty utilized: {len([f for f in self.faculty if self.faculty_hours[f.id] > 0])}/{len(self.faculty)}")
            print(f"   🏫 Rooms utilized: {len(set(c.room_id for c in self.cells))}/{len(self.rooms)}\n")
            
            return self.timetable, conflicts, self.warnings
            
        except Exception as e:
            print(f"\n❌ Error: {str(e)}\n")
            raise
