"""
Greedy Timetable Generator
Fills slots based on simple availability without complex prioritization
"""
import time
from django.db import transaction
from .priority_queue_generator import PriorityQueueGenerator
from .common import CellAlreadyOccupiedError

class GreedyGenerator(PriorityQueueGenerator):
    """
    Greedy algorithm implementation.
    Sorts subjects by remaining hours and fills first available slot.
    """
    
    def generate(self) -> dict:
        """Main generation workflow for Greedy"""
        self.start_time = time.time()
        
        try:
            # Step 1: Load data
            self._load_data()
            
            # Step 2: Initialize grids (with Recess)
            self._initialize_grids()
            
            # Step 3: Fill Priority 1 - Special Classes (Always respect these)
            self._fill_special_classes()
            
            # Step 4: Fill Labs (Greedy approach usually fills labs first too as they are hard constraints)
            self._fill_labs()
            
            # Step 5: Fill Regular Classes (Pure Greedy)
            self._fill_greedy_regular()
            
            # Step 6: Save
            report = self.constraints.get_report()
            with transaction.atomic():
                timetables = self._save_timetables()
                # Update title to indicate Greedy
                for tt in timetables:
                    tt.title = tt.title.replace("Priority Queue", "Greedy Algorithm")
                    tt.save()
                    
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
                'error_message': str(e)
            }

    def _fill_greedy_regular(self):
        """Fill regular classes using simple greedy strategy"""
        # Sort subjects by total hours needed (descending) - simple heuristic
        regular_subjects = [s for s in self.subjects if not s.is_lab]
        regular_subjects.sort(key=lambda s: s.credits or 3, reverse=True)
        
        for subject in regular_subjects:
            hours_needed = subject.credits or 3
            
            for batch in self.batches:
                hours_assigned = 0
                
                # Try to fill all needed hours
                for _ in range(hours_needed):
                    # Find ANY available slot
                    slot = self._find_first_available_slot(batch.id, subject)
                    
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
                            
                            hours_assigned += 1
                            self.constraints.mark_fulfilled('regular', f'{subject.id}_{batch.id}_{hours_assigned}')
                        except CellAlreadyOccupiedError:
                            pass
                    else:
                        self.constraints.mark_unfulfilled(
                            'regular',
                            f'{subject.id}_{batch.id}_{hours_assigned + 1}',
                            'No available slots found (Greedy)'
                        )

    def _find_first_available_slot(self, batch_id, subject):
        """Find the very first available slot (no optimization)"""
        batch_grid = self.batch_grids.get(batch_id)
        teacher = self._find_teacher_for_subject(subject)
        if not teacher:
            return None
        
        teacher_grid = self.teacher_grids.get(teacher.id)
        
        # Iterate sequentially
        for day in self.working_days:
            for lecture_num in range(1, self.lectures_per_day + 1):
                if not batch_grid.is_occupied(day, lecture_num):
                    if not (teacher_grid and teacher_grid.is_occupied(day, lecture_num)):
                        # Just pick first available room
                        # In real greedy, we might check rooms, but let's assume room availability is less constrained than teachers
                        # or just pick a default room
                        from rooms.models import Room
                        room = Room.objects.filter(room_type='Lecture').first()
                        return (day, lecture_num, teacher, room)
        return None
