"""
Multi-Timetable Generator for creating multiple alternative timetables
"""
from .priority_queue_generator import PriorityQueueGenerator
from .greedy_generator import GreedyGenerator
from .backtracking_generator import BacktrackingGenerator
from .serializers import TimetableSerializer


class MultiTimetableGenerator:
    """
    Generates multiple alternative timetables for comparison
    """
    
    def __init__(self, batch, semester, owner, special_classes=None, config=None):
        self.batch = batch
        self.semester = semester
        self.owner = owner
        self.special_classes = special_classes or []
        self.config = config or {}
        self.generated_timetables = []
    
    def generate_alternatives(self, num_alternatives=4):
        self.generated_timetables = []
        
        # Define strategies for each alternative (Single Algorithm, Different Biases)
        strategies = [
            (PriorityQueueGenerator, "Balanced (Base)", False, 'BALANCED'),
            (PriorityQueueGenerator, "Teacher Preferences", True, 'TEACHER_PREF'),
            (PriorityQueueGenerator, "Room Efficiency", True, 'MIN_DISTANCE'),
            (PriorityQueueGenerator, "Load Balanced", True, 'PEAK_BALANCING')
        ]
        
        # Limit to requested number
        strategies = strategies[:num_alternatives]
        
        for i, (GenClass, strategy_name, randomize, opt_strategy) in enumerate(strategies):
            try:
                print(f"\n🔄 Attempting to generate alternative {i+1} ({strategy_name})...")
                
                # Configuration
                gen_config = {
                    'batch_ids': [self.batch.id],
                    'semester': self.semester,
                    'working_days': self.config.get('working_days', ['Mon', 'Tue', 'Wed', 'Thu', 'Fri']),
                    'lectures_per_day': self.config.get('lectures_per_day', 7),
                }
                
                # Create generator instance
                generator = GenClass(
                    config=gen_config,
                    owner=self.owner,
                    randomize=randomize,
                    optimization_strategy=opt_strategy  # Pass strategy
                )
                
                # Generate
                print(f"   Generating alternative {i+1}...")
                result = generator.generate()
                
                if result['success']:
                    # Fetch the generated timetable object
                    from .models import Timetable
                    timetable_id = result['timetables'][0]
                    timetable = Timetable.objects.get(id=timetable_id)
                    
                    # Update title to reflect strategy
                    timetable.title = f"{self.batch.code} - {strategy_name}"
                    timetable.save()
                    
                    self.generated_timetables.append(timetable)
                    print(f"   ✓ Alternative {i+1}: Success ({result['fulfillment_percentage']:.1f}%)")
                else:
                    print(f"   ⚠️  Alternative {i+1}: Generation failed - {result.get('error_type')}")
                    
            except Exception as e:
                import traceback
                print(f"   ❌ Error generating alternative {i+1}:")
                traceback.print_exc()
                continue
        
        return self.generated_timetables

    def get_comparison_data(self):
        """
        Get comparison metrics for all generated alternatives
        
        Returns:
            Dictionary with comparison data including:
            - alternatives: List of alternatives with their metrics
            - metrics_comparison: Side-by-side metric comparison
            - recommendations: Which alternative is best for what criteria
        """
        if not self.generated_timetables:
            return {
                'alternatives': [],
                'metrics_comparison': {},
                'recommendations': []
            }
        
        # Serialize timetables
        alternatives_data = []
        for idx, timetable in enumerate(self.generated_timetables, 1):
            # Calculate basic metrics
            cells_count = timetable.cells.count() if hasattr(timetable.cells,  'count') else 0
            
            # Get conflict count if available
            conflict_count = 0
            try:
                from conflicts.models import Conflict
                conflict_count = Conflict.objects.filter(timetable=timetable).count()
            except:
                pass
            
            # Calculate quality score (simplified)
            quality_score = 100 - (conflict_count * 10)  # Deduct 10 points per conflict
            quality_score = max(0, min(100, quality_score))
            
            alternatives_data.append({
                'timetable_id': timetable.id,
                'alternative_number': idx,
                'title': timetable.title,
                'quality_score': quality_score,
                'conflict_count': conflict_count,
                'cells_count': cells_count,
                'status': timetable.status,
                'created_at': timetable.created_at.isoformat() if hasattr(timetable, 'created_at') else None,
                # New metric fields with safe defaults (computed elsewhere if available)
                'workload_balance': getattr(timetable, 'workload_balance', 0.0),
                'constraint_satisfaction_rate': getattr(timetable, 'constraint_satisfaction_rate', 0.0),
                'room_utilization_percentage': getattr(timetable, 'room_utilization_percentage', 0.0),
                'avg_gaps_per_day': getattr(timetable, 'avg_gaps_per_day', 0.0),
            })
        
        # Metrics comparison (simplified)
        metrics_comparison = {
            'average_quality': sum(alt['quality_score'] for alt in alternatives_data) / len(alternatives_data) if alternatives_data else 0,
            'best_quality': max((alt['quality_score'] for alt in alternatives_data), default=0),
            'total_conflicts': sum(alt['conflict_count'] for alt in alternatives_data),
        }
        
        # Recommendations (structured)
        recommendations = []
        if alternatives_data:
            # Best overall recommendation
            best_quality = max(alternatives_data, key=lambda x: x['quality_score'])
            recommendations.append({
                'type': 'best_overall',
                'alternative': best_quality['alternative_number'],
                'reason': f"Highest quality score ({best_quality['quality_score']})",
                'timetable_id': best_quality['timetable_id']
            })

            # Zero conflicts recommendation
            min_conflicts = min(alternatives_data, key=lambda x: x['conflict_count'])
            if min_conflicts['conflict_count'] == 0:
                recommendations.append({
                    'type': 'zero_conflicts',
                    'alternative': min_conflicts['alternative_number'],
                    'reason': "Zero conflicts",
                    'timetable_id': min_conflicts['timetable_id']
                })

        
        return {
            'alternatives': alternatives_data,
            'metrics_comparison': metrics_comparison,
            'recommendations': recommendations
        }
