import random
import copy
from collections import defaultdict
from django.db.models import Q
from .models import Timetable, TimetableCell, SpecialClass
from subjects.models import Subject
from faculty.models import Faculty, FacultyAvailability, FacultyWorkloadConstraints, FacultySubject
from rooms.models import Room
from curriculum.models import Curriculum
from batches.models import Batch

class TimetableGeneratorV2:
    def __init__(self, batch_ids, semester, config):
        self.batch_ids = batch_ids
        self.semester = semester
        self.config = config
        self.days = config.get('working_days', ['Mon', 'Tue', 'Wed', 'Thu', 'Fri'])
        self.periods_per_day = config.get('lectures_per_day', 7)
        self.recess_period = self._calculate_recess(self.periods_per_day)
        
        # Global State
        self.batches = []
        self.subjects_map = {} # subject_id -> Subject
        self.teachers_map = {} # teacher_id -> Faculty
        self.rooms_map = {} # room_id -> Room
        
        # Mappings
        self.batch_curriculum = defaultdict(list) # batch_id -> [Curriculum entries]
        self.teacher_subjects = defaultdict(list) # teacher_id -> [subject_ids]
        self.subject_teachers = defaultdict(list) # subject_id -> [teacher_ids]
        self.teacher_availability = defaultdict(set) # (teacher_id, day, period) -> status
        self.teacher_constraints = {} # teacher_id -> Constraints object
        
    def _calculate_recess(self, n):
        if n % 2 == 0:
            return (n // 2) + 1
        else:
            return ((n + 1) // 2) + 1

    def generate(self, num_candidates=5):
        """
        Main entry point to generate N candidate timetables.
        """
        self._preprocess()
        
        candidates = []
        for i in range(num_candidates):
            # Global state for this candidate
            grids = {b.id: self._initialize_grid() for b in self.batches}
            
            # Resource tracking for this candidate
            teacher_bookings = defaultdict(set) # (teacher_id, day, period)
            room_bookings = defaultdict(set) # (room_id, day, period)
            
            # Constraint Tracker for this candidate
            tracker = defaultdict(int) # reason -> count
            
            # 1. Place Fixed Classes
            self._place_fixed_classes(grids, teacher_bookings, room_bookings, tracker)
            
            # 2. Place Labs
            self._place_labs(grids, teacher_bookings, room_bookings, tracker)
                
            # 3. Fill Lectures
            self._fill_lectures(grids, teacher_bookings, room_bookings, tracker)
            
            # 4. Score
            score = self._calculate_score(grids)
            
            candidates.append({
                'grids': grids,
                'score': score,
                'tracker': dict(tracker)
            })
            
        # Sort by score descending
        candidates.sort(key=lambda x: x['score'], reverse=True)
        return candidates

    def generate_suggestions(self, candidate):
        """
        Analyze failure logs and generate actionable suggestions.
        """
        tracker = candidate.get('tracker', {})
        suggestions = []
        
        if tracker.get('room_unavailable', 0) > 5:
            suggestions.append("High room contention. Consider adding more classrooms or enabling Saturday classes.")
            
        if tracker.get('teacher_unavailable', 0) > 10:
            suggestions.append("Faculty shortage detected. Some subjects have no available teachers for many slots.")
            
        if tracker.get('max_daily_lectures', 0) > 5:
            suggestions.append("Students are hitting max daily lectures limit. Consider increasing 'Lectures Per Day' or extending working days.")
            
        # Check for empty slots
        empty_slots = 0
        for b_id, grid in candidate['grids'].items():
            for day in grid:
                for p in grid[day]:
                    if grid[day][p] is None:
                        empty_slots += 1
                        
        if empty_slots > 0:
            suggestions.append(f"Found {empty_slots} empty slots. Try relaxing constraints or adding more resources.")
            
        return suggestions

    def _preprocess(self):
        """
        Load data, build maps, validate inputs.
        """
        # Load Batches
        self.batches = list(Batch.objects.filter(id__in=self.batch_ids))
        
        # Load Curriculum for all batches
        curriculum_entries = Curriculum.objects.filter(
            course__in=[b.course for b in self.batches],
            year__in=[b.year for b in self.batches],
            semester=self.semester
        ).select_related('subject')
        
        for entry in curriculum_entries:
            self.subjects_map[entry.subject.id] = entry.subject
            # Map to batches that match this course/year
            for b in self.batches:
                if b.course_id == entry.course_id and b.year == entry.year:
                    self.batch_curriculum[b.id].append(entry)

        # Load Teachers
        # Fetch all teachers who teach the subjects in the curriculum
        subject_ids = self.subjects_map.keys()
        relevant_faculty_ids = FacultySubject.objects.filter(
            subject_id__in=subject_ids
        ).values_list('faculty_id', flat=True).distinct()
        
        faculty = Faculty.objects.filter(id__in=relevant_faculty_ids)

        for f in faculty:
            self.teachers_map[f.id] = f
            
        # Load Faculty Subjects
        # We only care about the subjects relevant to our current generation context
        # But for conflict checking, we might need to know ALL subjects these teachers teach?
        # For now, let's load all their assignments to be safe
        fs_entries = FacultySubject.objects.filter(faculty__in=faculty)
        for fs in fs_entries:
            self.teacher_subjects[fs.faculty_id].append(fs.subject_id)
            self.subject_teachers[fs.subject_id].append(fs.faculty_id)
            
        # Load Constraints
        constraints = FacultyWorkloadConstraints.objects.filter(faculty__in=faculty)
        for c in constraints:
            self.teacher_constraints[c.faculty_id] = c
            
        # Load Rooms
        self.rooms = list(Room.objects.all())
        for r in self.rooms:
            self.rooms_map[r.id] = r
            
        # Load Fixed Classes (SpecialClass)
        self.fixed_classes = list(SpecialClass.objects.filter(
            batch__in=self.batches,
            semester=self.semester,
            is_active=True
        ).select_related('batch', 'subject', 'teacher', 'room'))

    def _initialize_grid(self):
        grid = {}
        for day in self.days:
            grid[day] = {}
            for p in range(1, self.periods_per_day + 1):
                if p == self.recess_period:
                    grid[day][p] = {'type': 'RECESS'}
                else:
                    grid[day][p] = None
        return grid

    def _place_fixed_classes(self, grids, teacher_bookings, room_bookings, tracker):
        for fc in self.fixed_classes:
            batch_id = fc.batch.id
            if batch_id not in grids: continue
            
            day = fc.day
            period = fc.lecture_number
            
            if day not in grids[batch_id] or period not in grids[batch_id][day]:
                continue
                
            # Check if slot is free
            if grids[batch_id][day][period] is not None:
                tracker['fixed_class_conflict'] += 1
                continue
                
            # Place it
            grids[batch_id][day][period] = {
                'type': 'FIXED',
                'subject_id': fc.subject.id,
                'teacher_id': fc.teacher.id,
                'room_id': fc.room.id if fc.room else None,
                'is_lab': fc.is_lab
            }
            
            # Book resources
            teacher_bookings[(fc.teacher.id, day, period)].add(batch_id)
            if fc.room:
                room_bookings[(fc.room.id, day, period)].add(batch_id)

    def _place_labs(self, grids, teacher_bookings, room_bookings, tracker):
        for batch in self.batches:
            # Get lab subjects
            lab_entries = [e for e in self.batch_curriculum[batch.id] if e.subject.is_lab]
            # Sort by duration desc
            lab_entries.sort(key=lambda e: e.subject.lab_duration, reverse=True)
            
            for entry in lab_entries:
                subject = entry.subject
                sessions_needed = subject.lectures_per_week // subject.lab_duration
                
                for _ in range(sessions_needed):
                    if not self._place_single_lab_session(batch, subject, grids, teacher_bookings, room_bookings, tracker):
                        tracker['lab_placement_failed'] += 1

    def _place_single_lab_session(self, batch, subject, grids, teacher_bookings, room_bookings, tracker):
        duration = subject.lab_duration
        days = list(self.days)
        random.shuffle(days)
        
        for day in days:
            for p in range(1, self.periods_per_day - duration + 2):
                slots = range(p, p + duration)
                
                if self.recess_period in slots:
                    continue
                    
                if any(grids[batch.id][day][s] is not None for s in slots):
                    continue
                    
                teachers = self._get_available_teachers(subject.id, day, slots, teacher_bookings)
                if not teachers:
                    tracker['teacher_unavailable'] += 1
                    continue
                teacher_id = teachers[0]
                
                rooms = self._get_available_rooms(day, slots, room_bookings, is_lab=True)
                if not rooms:
                    tracker['room_unavailable'] += 1
                    continue
                room_id = rooms[0]
                
                for s in slots:
                    grids[batch.id][day][s] = {
                        'type': 'LAB',
                        'subject_id': subject.id,
                        'teacher_id': teacher_id,
                        'room_id': room_id,
                        'is_lab': True
                    }
                    teacher_bookings[(teacher_id, day, s)].add(batch.id)
                    room_bookings[(room_id, day, s)].add(batch.id)
                return True
        return False

    def _fill_lectures(self, grids, teacher_bookings, room_bookings, tracker):
        tasks = []
        for batch in self.batches:
            for entry in self.batch_curriculum[batch.id]:
                if entry.subject.is_lab: continue
                
                placed = 0
                for day in self.days:
                    for p in grids[batch.id][day]:
                        cell = grids[batch.id][day][p]
                        if cell and cell.get('subject_id') == entry.subject.id:
                            placed += 1
                            
                remaining = entry.subject.lectures_per_week - placed
                if remaining > 0:
                    tasks.append({
                        'batch': batch,
                        'subject': entry.subject,
                        'remaining': remaining,
                        'priority': 1 if entry.is_core else 0
                    })
                    
        tasks.sort(key=lambda t: (t['priority'], t['remaining']), reverse=True)
        
        for task in tasks:
            for _ in range(task['remaining']):
                if not self._place_single_lecture(task['batch'], task['subject'], grids, teacher_bookings, room_bookings, tracker):
                    tracker['lecture_placement_failed'] += 1

    def _place_single_lecture(self, batch, subject, grids, teacher_bookings, room_bookings, tracker):
        days = list(self.days)
        random.shuffle(days)
        
        for day in days:
            daily_count = 0
            for p in grids[batch.id][day]:
                cell = grids[batch.id][day][p]
                if cell and cell.get('subject_id') == subject.id:
                    daily_count += 1
            if daily_count >= 2:
                tracker['max_daily_lectures'] += 1
                continue
                
            for p in range(1, self.periods_per_day + 1):
                if p == self.recess_period: continue
                if grids[batch.id][day][p] is not None: continue
                
                teachers = self._get_available_teachers(subject.id, day, [p], teacher_bookings)
                if not teachers:
                    tracker['teacher_unavailable'] += 1
                    continue
                teacher_id = teachers[0]
                
                rooms = self._get_available_rooms(day, [p], room_bookings, is_lab=False)
                if not rooms:
                    tracker['room_unavailable'] += 1
                    continue
                room_id = rooms[0]
                
                grids[batch.id][day][p] = {
                    'type': 'LECTURE',
                    'subject_id': subject.id,
                    'teacher_id': teacher_id,
                    'room_id': room_id,
                    'is_lab': False
                }
                teacher_bookings[(teacher_id, day, p)].add(batch.id)
                room_bookings[(room_id, day, p)].add(batch.id)
                return True
        return False

    def _get_available_teachers(self, subject_id, day, periods, teacher_bookings):
        candidates = self.subject_teachers.get(subject_id, [])
        available = []
        for tid in candidates:
            if any((tid, day, p) in teacher_bookings for p in periods):
                continue
            
            # Utilization Buffer (Leave Factor)
            # Check if teacher is already booked for > 80% of slots today
            # This is a heuristic to simulate "Average number of leaves" or workload balance
            daily_load = 0
            for p in range(1, self.periods_per_day + 1):
                if (tid, day, p) in teacher_bookings:
                    daily_load += 1
            
            if daily_load >= (self.periods_per_day * 0.8):
                continue

            available.append(tid)
        return available

    def _get_available_rooms(self, day, periods, room_bookings, is_lab=False):
        candidates = [r.id for r in self.rooms]
        available = []
        for rid in candidates:
            if any((rid, day, p) in room_bookings for p in periods):
                continue
            available.append(rid)
        return available

    def _calculate_score(self, grids):
        score = 1000
        total_empty = 0
        for batch_id in grids:
            for day in grids[batch_id]:
                for p in grids[batch_id][day]:
                    if grids[batch_id][day][p] is None:
                        total_empty += 1
        score -= (total_empty * 10)
        return score

    def save_candidate(self, candidate, owner):
        """
        Save a candidate solution to the database.
        Returns a list of created Timetable objects (one per batch).
        """
        grids = candidate['grids']
        score = candidate['score']
        created_timetables = []
        
        for batch in self.batches:
            if batch.id not in grids: continue
            
            # Create Timetable
            timetable = Timetable.objects.create(
                batch=batch,
                semester=self.semester,
                owner=owner,
                status='DRAFT',
                title=f"Generated Timetable (Score: {score})",
                config=self.config,
                quality_score=score
            )
            
            # Create Cells
            grid = grids[batch.id]
            cells = []
            for day in grid:
                for p in grid[day]:
                    cell_data = grid[day][p]
                    if cell_data and cell_data.get('type') != 'RECESS':
                        cells.append(TimetableCell(
                            timetable=timetable,
                            day=day,
                            period=p,
                            subject_id=cell_data['subject_id'],
                            faculty_id=cell_data['teacher_id'],
                            room_id=cell_data['room_id'],
                            is_lab=cell_data.get('is_lab', False),
                            priority_level=1 if cell_data.get('type') == 'FIXED' else 3
                        ))
            
            TimetableCell.objects.bulk_create(cells)
            created_timetables.append(timetable)
            
        return created_timetables
