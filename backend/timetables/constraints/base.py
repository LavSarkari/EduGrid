"""
Base classes for Multi-Layer Constraint Model
"""
from abc import ABC, abstractmethod
from typing import Callable, Dict, List, Any, Optional
from enum import Enum


class ConstraintType(Enum):
    """Types of constraints in the system"""
    HARD = "L1_HARD"
    SOFT = "L2_SOFT"
    INSTITUTIONAL = "L3_INSTITUTIONAL"
    DYNAMIC = "L4_DYNAMIC"


class ConstraintViolation:
    """Represents a constraint violation"""
    def __init__(self, constraint_id: str, message: str, severity: str, details: Dict = None):
        self.constraint_id = constraint_id
        self.message = message
        self.severity = severity  # CRITICAL, HIGH, MEDIUM, LOW
        self.details = details or {}
    
    def __repr__(self):
        return f"<Violation: {self.constraint_id} - {self.severity}>"


class Constraint(ABC):
    """Abstract base class for all constraints"""
    
    def __init__(self, constraint_id: str, name: str, description: str, 
                 weight: float = 1.0, is_hard: bool = True):
        self.constraint_id = constraint_id
        self.name = name
        self.description = description
        self.weight = weight
        self.is_hard = is_hard
        self.enabled = True
    
    @abstractmethod
    def check(self, context: Dict[str, Any]) -> bool:
        """
        Check if constraint is satisfied
        
        Args:
            context: Dictionary containing all necessary information for checking
                    (teacher, room, day, period, existing_assignments, etc.)
        
        Returns:
            bool: True if constraint is satisfied, False otherwise
        """
        pass
    
    @abstractmethod
    def get_violation_penalty(self, context: Dict[str, Any]) -> float:
        """
        Calculate penalty for violating this constraint
        
        Returns:
            float: Penalty value (0 = no violation)
        """
        pass
    
    def get_violation_details(self, context: Dict[str, Any]) -> Optional[ConstraintViolation]:
        """Get detailed violation information"""
        if self.check(context):
            return None
        
        return ConstraintViolation(
            constraint_id=self.constraint_id,
            message=f"{self.name} violated",
            severity="CRITICAL" if self.is_hard else "MEDIUM",
            details=context
        )


class ConstraintLayer:
    """Represents one layer of constraints (L1/L2/L3/L4)"""
    
    def __init__(self, layer_type: ConstraintType, priority: int):
        self.layer_type = layer_type
        self.priority = priority  # Higher = more important
        self.constraints: List[Constraint] = []
    
    def add_constraint(self, constraint: Constraint):
        """Add a constraint to this layer"""
        self.constraints.append(constraint)
    
    def check_all(self, context: Dict[str, Any]) -> tuple[bool, List[ConstraintViolation]]:
        """
        Check all constraints in this layer
        
        Returns:
            tuple: (all_satisfied, violations)
        """
        violations = []
        all_satisfied = True
        
        for constraint in self.constraints:
            if not constraint.enabled:
                continue
            
            if not constraint.check(context):
                all_satisfied = False
                violation = constraint.get_violation_details(context)
                if violation:
                    violations.append(violation)
        
        return all_satisfied, violations
    
    def calculate_score(self, context: Dict[str, Any]) -> float:
        """Calculate optimization score for soft constraints"""
        score = 0.0
        
        for constraint in self.constraints:
            if not constraint.enabled:
                continue
            
            if constraint.check(context):
                score += constraint.weight
            else:
                score -= constraint.get_violation_penalty(context)
        
        return score


class ConstraintGraph:
    """Manages all constraint layers"""
    
    def __init__(self):
        self.layers: Dict[ConstraintType, ConstraintLayer] = {
            ConstraintType.HARD: ConstraintLayer(ConstraintType.HARD, priority=100),
            ConstraintType.SOFT: ConstraintLayer(ConstraintType.SOFT, priority=50),
            ConstraintType.INSTITUTIONAL: ConstraintLayer(ConstraintType.INSTITUTIONAL, priority=75),
            ConstraintType.DYNAMIC: ConstraintLayer(ConstraintType.DYNAMIC, priority=90),
        }
    
    def add_constraint(self, layer_type: ConstraintType, constraint: Constraint):
        """Add a constraint to specific layer"""
        self.layers[layer_type].add_constraint(constraint)
    
    def validate_hard_constraints(self, context: Dict[str, Any]) -> tuple[bool, List[ConstraintViolation]]:
        """
        Validate all hard constraints (L1)
        
        Returns:
            tuple: (is_valid, violations)
        """
        return self.layers[ConstraintType.HARD].check_all(context)
    
    def calculate_assignment_score(self, context: Dict[str, Any]) -> Dict[str, float]:
        """
        Calculate overall score for an assignment considering soft and institutional constraints
        
        Returns:
            Dict with scores per layer
        """
        scores = {}
        
        # Soft constraints score
        scores['soft'] = self.layers[ConstraintType.SOFT].calculate_score(context)
        
        # Institutional constraints score
        scores['institutional'] = self.layers[ConstraintType.INSTITUTIONAL].calculate_score(context)
        
        # Weighted total
        scores['total'] = (
            scores['soft'] * 0.6 +  # 60% weight to soft optimization
            scores['institutional'] * 0.4  # 40% weight to institutional rules
        )
        
        return scores
    
    def get_all_violations(self, context: Dict[str, Any]) -> Dict[str, List[ConstraintViolation]]:
        """Get violations from all layers"""
        all_violations = {}
        
        for layer_type, layer in self.layers.items():
            _, violations = layer.check_all(context)
            if violations:
                all_violations[layer_type.value] = violations
        
        return all_violations
