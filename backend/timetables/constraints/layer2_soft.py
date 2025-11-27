"""
Layer 2: Soft Constraints (OPTIMIZE AS MUCH AS POSSIBLE)
These constraints improve quality but can be violated if necessary
"""
from typing import Dict, Any
from collections import defaultdict
from .base import Constraint


class WorkloadDistributionConstraint(Constraint):
    """Equal workload distribution across the week"""
    
    def __init__(self):
        super().__init__(
            constraint_id="L2_WORKLOAD_DISTRIBUTION",
            name="Workload Distribution",
            description="Distribute teacher workload evenly across the week",
            weight=50.0,
            is_hard=False
        )
    
    def check(self, context: Dict[str, Any]) -> bool:
        """Check if adding this class improves workload distribution"""
        teacher = context.get('teacher')
        day = context.get('day')
        current_assignments = context.get('current_assignments', [])
        
        if not teacher:
            return True
        
        # Count teacher's classes per day
        daily_counts = defaultdict(int)
        for assignment in current_assignments:
            if assignment.get('teacher') == teacher:
                daily_counts[assignment.get('day')] += 1
        
        # Calculate variance
        if not daily_counts:
            return True
        
        mean = sum(daily_counts.values()) / len(daily_counts)
        variance = sum((count - mean) ** 2 for count in daily_counts.values())
        
        # Check if adding to this day keeps variance low
        new_count = daily_counts[day] + 1
        new_variance = sum((count - mean) ** 2 for d, count in daily_counts.items() if d != day)
        new_variance += (new_count - mean) ** 2
        
        # Prefer if new variance is not significantly higher
        return new_variance <= variance * 1.2
    
    def get_violation_penalty(self, context: Dict[str, Any]) -> float:
        return self.weight


class AvoidBackToBackHeavySubjectsConstraint(Constraint):
    """Avoid scheduling heavy subjects consecutively"""
    
    def __init__(self):
        super().__init__(
            constraint_id="L2_NO_CONSECUTIVE_HEAVY",
            name="Avoid Back-to-Back Heavy Subjects",
            description="Heavy subjects should not be consecutive",
            weight=40.0,
            is_hard=False
        )
    
    def check(self, context: Dict[str, Any]) -> bool:
        subject = context.get('subject')
        batch_id = context.get('batch_id')
        day = context.get('day')
        period = context.get('period')
        current_assignments = context.get('current_assignments', [])
        
        # Check if subject is heavy (for now, lab subjects are considered heavy)
        if not subject or not subject.is_lab:
            return True
        
        # Check previous period
        prev_assignment = next(
            (a for a in current_assignments 
             if a.get('batch_id') == batch_id and 
                a.get('day') == day and 
                a.get('period') == period - 1),
            None
        )
        
        if prev_assignment:
            prev_subject = prev_assignment.get('subject')
            if prev_subject and prev_subject.is_lab:
                return False  # Consecutive heavy subjects
        
        # Check next period
        next_assignment = next(
            (a for a in current_assignments 
             if a.get('batch_id') == batch_id and 
                a.get('day') == day and 
                a.get('period') == period + 1),
            None
        )
        
        if next_assignment:
            next_subject = next_assignment.get('subject')
            if next_subject and next_subject.is_lab:
                return False
        
        return True
    
    def get_violation_penalty(self, context: Dict[str, Any]) -> float:
        return self.weight


class TeacherPreferredTimeSlotsConstraint(Constraint):
    """Prefer teacher's preferred time slots"""
    
    def __init__(self):
        super().__init__(
            constraint_id="L2_TEACHER_PREFERENCES",
            name="Teacher Preferred Time Slots",
            description="Schedule classes in teacher's preferred times",
            weight=30.0,
            is_hard=False
        )
    
    def check(self, context: Dict[str, Any]) -> bool:
        teacher = context.get('teacher')
        day = context.get('day')
        period = context.get('period')
        
        if not teacher:
            return True
        
        # TODO: Fetch from TeacherPreference model when implemented
        # For now, assume morning slots (periods 1-3) are preferred
        preferred_periods = [1, 2, 3]
        
        return period in preferred_periods
    
    def get_violation_penalty(self, context: Dict[str, Any]) -> float:
        return self.weight * 0.5  # Half penalty for non-preferred slots


class LabClusteringConstraint(Constraint):
    """Labs should be clustered (consecutive periods)"""
    
    def __init__(self):
        super().__init__(
            constraint_id="L2_LAB_CLUSTERING",
            name="Lab Clustering",
            description="Lab sessions should be in consecutive periods",
            weight=35.0,
            is_hard=False
        )
    
    def check(self, context: Dict[str, Any]) -> bool:
        subject = context.get('subject')
        
        if not subject or not subject.is_lab:
            return True
        
        # Lab duration check - prefer 2 consecutive periods
        lab_duration = getattr(subject, 'lab_duration', 2)
        
        # This is already handled by the generation logic
        # This constraint just scores it positively
        return lab_duration == 2
    
    def get_violation_penalty(self, context: Dict[str, Any]) -> float:
        return self.weight * 0.3


class PeakHourLoadBalancingConstraint(Constraint):
    """Balance load during peak hours (middle periods)"""
    
    def __init__(self):
        super().__init__(
            constraint_id="L2_PEAK_HOUR_BALANCE",
            name="Peak Hour Load Balancing",
            description="Distribute classes evenly across all periods",
            weight=25.0,
            is_hard=False
        )
    
    def check(self, context: Dict[str, Any]) -> bool:
        period = context.get('period')
        current_assignments = context.get('current_assignments', [])
        
        # Count assignments per period
        period_counts = defaultdict(int)
        for assignment in current_assignments:
            period_counts[assignment.get('period')] += 1
        
        # Peak hours are typically periods 2-5
        peak_periods = [2, 3, 4, 5]
        
        if period not in peak_periods:
            return True
        
        # Check if this period is not overloaded
        avg_count =sum(period_counts.values()) / max(len(period_counts), 1)
        current_count = period_counts[period]
        
        return current_count <= avg_count * 1.3
    
    def get_violation_penalty(self, context: Dict[str, Any]) -> float:
        return self.weight * 0.4


class ElectivesNonOverlappingConstraint(Constraint):
    """Students' electives should not overlap"""
    
    def __init__(self):
        super().__init__(
            constraint_id="L2_ELECTIVES_NO_OVERLAP",
            name="Electives Non-Overlapping",
            description="Elective subjects for same semester should not overlap",
            weight=45.0,
            is_hard=False
        )
    
    def check(self, context: Dict[str, Any]) -> bool:
        subject = context.get('subject')
        day = context.get('day')
        period = context.get('period')
        semester = context.get('semester')
        department = context.get('department')
        current_assignments = context.get('current_assignments', [])
        
        if not subject or not subject.is_elective:
            return True
        
        # Check if another elective for same semester/dept is at this time
        for assignment in current_assignments:
            other_subject = assignment.get('subject')
            if (other_subject and 
                other_subject.is_elective and
                other_subject != subject and
                assignment.get('day') == day and
                assignment.get('period') == period and
                assignment.get('semester') == semester and
                assignment.get('department') == department):
                return False
        
        return True
    
    def get_violation_penalty(self, context: Dict[str, Any]) -> float:
        return self.weight


class SoftConstraintOptimizer:
    """Optimizer for all L2 soft constraints"""
    
    def __init__(self):
        self.constraints = [
            WorkloadDistributionConstraint(),
            AvoidBackToBackHeavySubjectsConstraint(),
            TeacherPreferredTimeSlotsConstraint(),
            LabClusteringConstraint(),
            PeakHourLoadBalancingConstraint(),
            ElectivesNonOverlappingConstraint(),
        ]
    
    def calculate_score(self, context: Dict[str, Any]) -> float:
        """
        Calculate optimization score for an assignment
        
        Returns:
            float: Score (higher is better)
        """
        score = 0.0
        
        for constraint in self.constraints:
            if constraint.check(context):
                score += constraint.weight
            else:
                score -= constraint.get_violation_penalty(context)
        
        return score
    
    def get_all_constraints(self):
        """Get list of all soft constraints"""
        return self.constraints
    
    def get_recommendations(self, context: Dict[str, Any]) -> list:
        """Get recommendations for improving the assignment"""
        recommendations = []
        
        for constraint in self.constraints:
            if not constraint.check(context):
                recommendations.append({
                    'constraint_id': constraint.constraint_id,
                    'name': constraint.name,
                    'penalty': constraint.get_violation_penalty(context),
                    'suggestion': constraint.description
                })
        
        return sorted(recommendations, key=lambda x: x['penalty'], reverse=True)
