"""
Backtracking Timetable Generator
Uses Constraint Satisfaction Problem (CSP) approach with backtracking
"""
import time
import random
from django.db import transaction
from .priority_queue_generator import PriorityQueueGenerator
from .common import CellAlreadyOccupiedError
from rooms.models import Room

class BacktrackingGenerator(PriorityQueueGenerator):
    """
    Backtracking algorithm implementation.
    Tries to find a complete solution by exploring the search space.
    """
    
    def __init__(self, config, owner, randomize=False):
        super().__init__(config, owner, randomize)
        self.classes_to_schedule = []
        self.backtrack_count = 0
        self.max_backtracks = 10000  # Safety limit
        
    def generate(self) -> dict:
        """Main generation workflow for Backtracking"""
        self.start_time = time.time()
        
        try:
            # Step 1: Load data
            self._load_data()
            
            # Step 2: Initialize grids (with Recess)
            self._initialize_grids()
            
            # Step 3: Fill Priority 1 - Special Classes
            self._fill_special_classes()
            
            # Step 4: Fill Labs
            self._fill_labs()
            
            # Step 5: Prepare Regular Classes for Backtracking
            self._prepare_classes()
            
            # Step 6: Solve
            success = self._solve_backtracking(0)
            
            if not success:
                # If failed, we might have a partial schedule or just fail
                # For now, let's save what we have or report failure
                pass
            
            # Step 7: Save
            report = self.constraints.get_report()
            with transaction.atomic():
                timetables = self._save_timetables()
                # Update title
                for tt in timetables:
                    tt.title = tt.title.replace("Priority Queue", "Backtracking Algorithm")
                    tt.save()
                    
                constraint_report = self._save_constraint_report(timetables[0] if timetables else None, report)
            
            duration = time.time() - self.start_time
            
            return {
                'success': True, # We return true even if partial, but report will show fulfillment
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
                'error_message': str(e)
            }

    def _prepare_classes(self):
        """Flatten all regular classes into a list of tasks"""
        self.classes_to_schedule = []
        regular_subjects = [s for s in self.subjects if not s.is_lab]
        
        # Sort by difficulty (heuristic: more credits first)
        regular_subjects.sort(key=lambda s: s.credits or 3, reverse=True)
        
        for subject in regular_subjects:
            hours_needed = subject.credits or 3
            teacher = self._find_teacher_for_subject(subject)
            
            for batch in self.batches:
                for _ in range(hours_needed):
                    self.classes_to_schedule.append({
                        'subject': subject,
                        'batch': batch,
                        'teacher': teacher
                    })

    def _solve_backtracking(self, index):
        """Recursive backtracking solver"""
        # Base case: All classes scheduled
        if index >= len(self.classes_to_schedule):
            return True
            
        # Safety check
        self.backtrack_count += 1
        if self.backtrack_count > self.max_backtracks:
            return False # Give up to avoid timeout
            
        item = self.classes_to_schedule[index]
        batch = item['batch']
        teacher = item['teacher']
        subject = item['subject']
        
        if not teacher:
            # Cannot schedule without teacher, skip (mark unfulfilled later implicitly)
            return self._solve_backtracking(index + 1)
        
        # Get available slots
        # Heuristic: Shuffle slots to add randomness and avoid getting stuck in same pattern
        slots = [(d, p) for d in self.working_days for p in range(1, self.lectures_per_day + 1)]
        if self.randomize:
            random.shuffle(slots)
            
        for day, period in slots:
            if self._is_valid(batch, teacher, day, period):
                # Assign
                room = Room.objects.filter(room_type='Lecture').first() # Simplified room assignment
                self._assign(batch, teacher, subject, room, day, period)
                
                # Recurse
                if self._solve_backtracking(index + 1):
                    return True
                
                # Backtrack
                self._unassign(batch, teacher, day, period)
                
        return False

    def _is_valid(self, batch, teacher, day, period):
        # Check batch grid
        if self.batch_grids[batch.id].is_occupied(day, period): return False
        # Check teacher grid
        if self.teacher_grids[teacher.id].is_occupied(day, period): return False
        return True

    def _assign(self, batch, teacher, subject, room, day, period):
        assignment = {
            'subject': subject,
            'teacher': teacher,
            'room': room,
            'is_lab': False,
            'is_special': False,
            'priority': 3
        }
        self.batch_grids[batch.id].assign(day, period, assignment)
        self.teacher_grids[teacher.id].assign(day, period, assignment)
        
    def _unassign(self, batch, teacher, day, period):
        self.batch_grids[batch.id].unassign(day, period)
        self.teacher_grids[teacher.id].unassign(day, period)
