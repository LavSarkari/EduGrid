"""
Conflict Detection and Pre-Generation Validation
Implements 40% threshold rule and provides resolution suggestions
"""

from typing import Dict, List, Tuple
from dataclasses import dataclass, field
from collections import defaultdict

from django.db.models import Count, Q
from batches.models import Batch
from subjects.models import Subject
from faculty.models import Faculty, FacultySubject, FacultyWorkloadConstraints
from rooms.models import Room
from curriculum.models import Curriculum


@dataclass
class Conflict:
    """Represents a single conflict"""
    type: str
    severity: str  # 'critical', 'high', 'medium', 'low'
    message: str
    suggestions: List[str] = field(default_factory=list)
    metadata: Dict = field(default_factory=dict)


@dataclass
class ConflictReport:
    """Complete conflict analysis report"""
    can_generate: bool
    total_constraints: int
    violations: int
    violation_percentage: float
    conflicts: List[Conflict] = field(default_factory=list)
    
    def add_conflict(self, conflict: Conflict):
        """Add a conflict to the report"""
        self.conflicts.append(conflict)
        self.violations += 1
        self.violation_percentage = (self.violations / self.total_constraints * 100) if self.total_constraints > 0 else 0
        
        # Update can_generate based on 40% threshold
        if self.violation_percentage > 40:
            self.can_generate = False


class PreGenerationValidator:
    """
    Validates configuration before generation
    Checks for critical conflicts that would prevent successful generation
    """
    
    THRESHOLD_PERCENTAGE = 40.0  # 40% threshold
    
    def __init__(self, batch: Batch, semester: int, config: Dict):
        self.batch = batch
        self.semester = semester
        self.config = config
        self.report = ConflictReport(
            can_generate=True,
            total_constraints=0,
            violations=0,
            violation_percentage=0.0
        )
    
    def validate(self) -> ConflictReport:
        """Run all validation checks"""
        print("🔍 Running pre-generation validation...")
        
        # Run all checks
        self._check_room_availability()
        self._check_teacher_subject_mapping()
        self._check_workload_constraints()
        self._check_curriculum_completeness()
        self._check_time_slot_sufficiency()
        
        # Calculate final statistics
        self.report.violation_percentage = (
            (self.report.violations / self.report.total_constraints * 100)
            if self.report.total_constraints > 0 else 0
        )
        
        # Apply 40% threshold rule
        if self.report.violation_percentage > self.THRESHOLD_PERCENTAGE:
            self.report.can_generate = False
            self.report.add_conflict(Conflict(
                type='threshold_exceeded',
                severity='critical',
                message=f'Constraint violation rate ({self.report.violation_percentage:.1f}%) exceeds {self.THRESHOLD_PERCENTAGE}% threshold',
                suggestions=[
                    'Review and resolve critical conflicts first',
                    'Adjust configuration parameters',
                    'Add more resources (teachers, rooms)',
                    'Reduce batch size or semester load'
                ]
            ))
        
        print(f"✓ Validation complete: {self.report.violations}/{self.report.total_constraints} violations ({self.report.violation_percentage:.1f}%)")
        
        return self.report
    
    def _check_room_availability(self):
        """Check if there are enough rooms for the batches"""
        self.report.total_constraints += 1
        
        # Get all batches that need to be scheduled (could be multiple sections)
        department_id = self.batch.department_id
        batches_to_schedule = Batch.objects.filter(
            department_id=department_id,
            year=self.batch.year
        ).count()
        
        # Get available rooms
        if department_id:
            available_rooms = Room.objects.filter(
                Q(department_id=department_id) | Q(department__isnull=True)
            ).filter(capacity__gte=self.batch.student_count).count()
        else:
            available_rooms = Room.objects.filter(
                capacity__gte=self.batch.student_count
            ).count()
        
        if available_rooms < batches_to_schedule:
            self.report.add_conflict(Conflict(
                type='insufficient_rooms',
                severity='critical',
                message=f'Only {available_rooms} suitable rooms available for {batches_to_schedule} batches',
                suggestions=[
                    f'Add at least {batches_to_schedule - available_rooms} more rooms with capacity ≥ {self.batch.student_count}',
                    'Reduce batch size to use smaller rooms',
                    'Schedule batches in different time slots',
                    'Use shared university rooms'
                ],
                metadata={
                    'available_rooms': available_rooms,
                    'batches_to_schedule': batches_to_schedule,
                    'required_capacity': self.batch.student_count
                }
            ))
    
    def _check_teacher_subject_mapping(self):
        """Check if all subjects have assigned teachers"""
        # Get subjects for this batch
        if not self.batch.course_id:
            return
        
        subjects = Curriculum.objects.filter(
            course_id=self.batch.course_id,
            year=self.batch.year,
            semester=self.semester
        ).select_related('subject')
        
        unmapped_subjects = []
        
        for curriculum_entry in subjects:
            self.report.total_constraints += 1
            subject = curriculum_entry.subject
            
            # Check if any faculty can teach this subject
            faculty_count = FacultySubject.objects.filter(
                subject=subject,
                faculty__department_id=self.batch.department_id
            ).count()
            
            if faculty_count == 0:
                unmapped_subjects.append(subject.name)
                self.report.add_conflict(Conflict(
                    type='teacher_not_assigned',
                    severity='critical',
                    message=f'No teacher assigned to "{subject.name}"',
                    suggestions=[
                        f'Assign at least one faculty member to teach {subject.name}',
                        'Complete faculty-subject mapping in onboarding',
                        'Hire additional faculty if needed'
                    ],
                    metadata={'subject_id': subject.id, 'subject_name': subject.name}
                ))
    
    def _check_workload_constraints(self):
        """Check if teacher workload constraints allow for the schedule"""
        if not self.batch.course_id:
            return
        
        # Get all subjects and their hours
        curriculum_entries = Curriculum.objects.filter(
            course_id=self.batch.course_id,
            year=self.batch.year,
            semester=self.semester
        ).select_related('subject')
        
        total_teaching_hours = sum(entry.credits for entry in curriculum_entries)
        
        # Get available faculty
        faculty_list = Faculty.objects.filter(department_id=self.batch.department_id)
        
        if not faculty_list.exists():
            return
        
        self.report.total_constraints += 1
        
        # Calculate total faculty capacity
        total_faculty_capacity = 0
        overloaded_faculty = []
        
        for faculty in faculty_list:
            try:
                constraints = FacultyWorkloadConstraints.objects.get(faculty=faculty)
                total_faculty_capacity += constraints.max_hours_per_week
                
                # Check if this faculty would be overloaded
                assigned_subjects = FacultySubject.objects.filter(
                    faculty=faculty,
                    subject__in=[entry.subject for entry in curriculum_entries]
                ).count()
                
                estimated_hours = assigned_subjects * (total_teaching_hours / len(faculty_list)) if len(faculty_list) > 0 else 0
                
                if estimated_hours > constraints.max_hours_per_week:
                    overloaded_faculty.append({
                        'name': faculty.name,
                        'estimated_hours': estimated_hours,
                        'max_hours': constraints.max_hours_per_week
                    })
            except FacultyWorkloadConstraints.DoesNotExist:
                # Assume default 18 hours/week
                total_faculty_capacity += 18
        
        if total_teaching_hours > total_faculty_capacity:
            self.report.add_conflict(Conflict(
                type='workload_exceeded',
                severity='high',
                message=f'Total teaching hours ({total_teaching_hours}) exceeds faculty capacity ({total_faculty_capacity})',
                suggestions=[
                    f'Add more faculty members (need at least {(total_teaching_hours - total_faculty_capacity) / 18} more)',
                    'Increase faculty workload limits (if acceptable)',
                    'Reduce subject load for this semester',
                    'Share faculty across departments'
                ],
                metadata={
                    'total_hours': total_teaching_hours,
                    'faculty_capacity': total_faculty_capacity,
                    'overloaded_faculty': overloaded_faculty
                }
            ))
    
    def _check_curriculum_completeness(self):
        """Check if curriculum is properly defined"""
        self.report.total_constraints += 1
        
        if not self.batch.course_id:
            self.report.add_conflict(Conflict(
                type='no_course_assigned',
                severity='critical',
                message='Batch has no course assigned',
                suggestions=[
                    'Assign a course to this batch',
                    'Complete onboarding process'
                ]
            ))
            return
        
        subject_count = Curriculum.objects.filter(
            course_id=self.batch.course_id,
            year=self.batch.year,
            semester=self.semester
        ).count()
        
        if subject_count == 0:
            self.report.add_conflict(Conflict(
                type='no_curriculum',
                severity='critical',
                message=f'No subjects defined for Year {self.batch.year}, Semester {self.semester}',
                suggestions=[
                    'Add subjects to curriculum for this year/semester',
                    'Complete curriculum setup in onboarding',
                    'Import curriculum from template'
                ]
            ))
    
    def _check_time_slot_sufficiency(self):
        """Check if there are enough time slots for all classes"""
        self.report.total_constraints += 1
        
        # Calculate available slots
        working_days = self.config.get('working_days', ['Mon', 'Tue', 'Wed', 'Thu', 'Fri'])
        start_time = self.config.get('start_time', '09:00')
        end_time = self.config.get('end_time', '16:00')
        slot_duration = self.config.get('slot_duration', 60)
        fixed_breaks = self.config.get('fixed_breaks', [])
        
        # Calculate periods
        try:
            h1, m1 = map(int, start_time.split(':'))
            h2, m2 = map(int, end_time.split(':'))
            total_minutes = (h2 * 60 + m2) - (h1 * 60 + m1)
            break_minutes = len(fixed_breaks) * self.config.get('break_duration', 60)
            available_minutes = total_minutes - break_minutes
            periods_per_day = max(1, available_minutes // slot_duration)
        except:
            periods_per_day = 7  # Default
        
        total_slots = len(working_days) * periods_per_day
        
        # Calculate required slots
        if self.batch.course_id:
            curriculum_entries = Curriculum.objects.filter(
                course_id=self.batch.course_id,
                year=self.batch.year,
                semester=self.semester
            )
            required_slots = sum(entry.credits for entry in curriculum_entries)
            
            if required_slots > total_slots:
                self.report.add_conflict(Conflict(
                    type='insufficient_time_slots',
                    severity='high',
                    message=f'Need {required_slots} slots but only {total_slots} available',
                    suggestions=[
                        f'Add more working days (currently {len(working_days)})',
                        'Extend daily hours',
                        'Reduce break duration',
                        'Reduce subject load'
                    ],
                    metadata={
                        'required_slots': required_slots,
                        'available_slots': total_slots,
                        'working_days': len(working_days),
                        'periods_per_day': periods_per_day
                    }
                ))


def validate_before_generation(batch: Batch, semester: int, config: Dict) -> Dict:
    """
    Convenience function to validate before generation
    Returns dict suitable for API response
    """
    validator = PreGenerationValidator(batch, semester, config)
    report = validator.validate()
    
    return {
        'can_generate': report.can_generate,
        'total_constraints': report.total_constraints,
        'violations': report.violations,
        'violation_percentage': round(report.violation_percentage, 2),
        'conflicts': [
            {
                'type': c.type,
                'severity': c.severity,
                'message': c.message,
                'suggestions': c.suggestions,
                'metadata': c.metadata
            }
            for c in report.conflicts
        ]
    }
