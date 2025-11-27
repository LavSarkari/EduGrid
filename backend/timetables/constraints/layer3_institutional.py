"""
Layer 3: Institutional Rules (NEP 2020, Multi-shift, Department preferences)
"""
from typing import Dict, Any
from .base import Constraint


class NEP2020ElectiveBlockConstraint(Constraint):
    """NEP 2020: Multidisciplinary elective blocks"""
    
    def __init__(self):
        super().__init__(
            constraint_id="L3_NEP2020_ELECTIVE_BLOCK",
            name="NEP 2020 Elective Blocks",
            description="Reserve time blocks for multidisciplinary electives",
            weight=60.0,
            is_hard=False
        )
    
    def check(self, context: Dict[str, Any]) -> bool:
        """Check if elective is scheduled in designated block"""
        subject = context.get('subject')
        period = context.get('period')
        
        if not subject or not subject.is_elective:
            return True
        
        # NEP 2020 recommends electives in last 2 periods
        elective_periods = [self.lectures_per_day - 1, self.lectures_per_day]
        
        return period in elective_periods
    
    def get_violation_penalty(self, context: Dict[str, Any]) -> float:
        return self.weight * 0.6


class MultiShiftConstraint(Constraint):
    """Multi-shift model (Shift A / Shift B)"""
    
    def __init__(self):
        super().__init__(
            constraint_id="L3_MULTI_SHIFT",
            name="Multi-Shift Scheduling",
            description="Support for multiple shifts (morning/afternoon)",
            weight=50.0,
            is_hard=False
        )
    
    def check(self, context: Dict[str, Any]) -> bool:
        """Check if batch is scheduled in correct shift"""
        batch = context.get('batch')
        period = context.get('period')
        
        if not batch:
            return True
        
        # Check if batch has shift preference
        shift = getattr(batch, 'shift', None)
        
        if shift == 'MORNING':
            # Morning shift: periods 1-4
            return period <= 4
        elif shift == 'AFTERNOON':
            # Afternoon shift: periods 5-8
            return period >= 5
        
        return True  # No shift preference
    
    def get_violation_penalty(self, context: Dict[str, Any]) -> float:
        return self.weight


class DepartmentTimePreferenceConstraint(Constraint):
    """Department-specific time preferences"""
    
    def __init__(self):
        super().__init__(
            constraint_id="L3_DEPT_TIME_PREF",
            name="Department Time Preferences",
            description="Honor department-specific scheduling preferences",
            weight=40.0,
            is_hard=False
        )
    
    def check(self, context: Dict[str, Any]) -> bool:
        """Check if scheduled according to department preferences"""
        department = context.get('department')
        period = context.get('period')
        subject = context.get('subject')
        
        if not department:
            return True
        
        # Example: Labs only after 10 AM (period 3 onwards)
        if subject and subject.is_lab:
            return period >= 3
        
        return True
    
    def get_violation_penalty(self, context: Dict[str, Any]) -> float:
        return self.weight * 0.5


class InstitutionalRuleValidator:
    """Validator for L3 institutional rules"""
    
    def __init__(self):
        self.constraints = [
            NEP2020ElectiveBlockConstraint(),
            MultiShiftConstraint(),
            DepartmentTimePreferenceConstraint(),
        ]
    
    def get_all_constraints(self):
        """Get list of all institutional constraints"""
        return self.constraints
    
    def calculate_score(self, context: Dict[str, Any]) -> float:
        """Calculate institutional compliance score"""
        score = 0.0
        
        for constraint in self.constraints:
            if constraint.check(context):
                score += constraint.weight
            else:
                score -= constraint.get_violation_penalty(context)
        
        return score
