    timetable_id: int
    alternative_number: int
    
    total_classes: int = 0
    conflict_count: int = 0
    quality_score: float = 0.0
    
    faculty_workload_balance: float = 0.0
    avg_faculty_hours: float = 0.0
    min_faculty_hours: int = 0
    max_faculty_hours: int = 0
    faculty_utilization: Dict[int, int] = field(default_factory=dict)
    
    room_utilization: Dict[int, int] = field(default_factory=dict)
    room_utilization_percentage: float = 0.0
    
    constraints_satisfied: int = 0
    constraints_total: int = 0
    constraint_satisfaction_rate: float = 0.0
    
    avg_gaps_per_day: float = 0.0
    max_consecutive_classes: int = 0
    days_utilized: int = 0
        self.special_classes = special_classes or []
        self.config = config or {}
        self.alternatives: List[Tuple[Timetable, TimetableAnalytics]] = []
        self.base_config = copy.deepcopy(config) if config else {}
    
        
        if variant_index == 0:
            config['variant_type'] = 'base'
            config['random_seed'] = 42
        elif variant_index == 1:
            config['variant_type'] = 'random_seed'
            config['random_seed'] = 123
        elif variant_index == 2:
            config['variant_type'] = 'start_day'
            config['random_seed'] = 456
        elif variant_index == 3:
            config['variant_type'] = 'shuffled_priority'
            config['random_seed'] = 789
        
        return config
    
    def _calculate_timetable_hash(self, timetable: Timetable) -> str:
        """Calculate a hash to detect duplicate timetables"""
        cells = TimetableCell.objects.filter(timetable=timetable).order_by('day', 'period')
        hash_str = "".join(f"{c.subject_id}-{c.day}-{c.period}|" for c in cells)
        return hash(hash_str)
    
    def _calculate_analytics(self, timetable: Timetable, alternative_number: int, conflicts: List) -> TimetableAnalytics:
        """Calculate comprehensive analytics for a timetable"""
        analytics = TimetableAnalytics(timetable_id=timetable.id, alternative_number=alternative_number)
        
        cells = list(TimetableCell.objects.filter(timetable=timetable).select_related('subject', 'faculty', 'room'))
        analytics.total_classes = len(cells)
        analytics.conflict_count = len(conflicts)
        
        # Faculty workload
        faculty_hours = defaultdict(int)
        for cell in cells:
            if cell.faculty:
                faculty_hours[cell.faculty.id] += 1
        
        analytics.faculty_utilization = dict(faculty_hours)
        
        if faculty_hours:
            hours_list = list(faculty_hours.values())
            analytics.avg_faculty_hours = sum(hours_list) / len(hours_list)
            analytics.min_faculty_hours = min(hours_list)
            analytics.max_faculty_hours = max(hours_list)
            
            mean = analytics.avg_faculty_hours
            variance = sum((x - mean) ** 2 for x in hours_list) / len(hours_list)
            analytics.faculty_workload_balance = variance ** 0.5
        
        # Room utilization
        room_hours = defaultdict(int)
        for cell in cells:
            if cell.room:
                room_hours[cell.room.id] += 1
        
        analytics.room_utilization = dict(room_hours)
        total_room_slots = len(room_hours) * 30
        used_room_slots = sum(room_hours.values())
        if total_room_slots > 0:
            analytics.room_utilization_percentage = (used_room_slots / total_room_slots) * 100
        
        # Constraints
        analytics.constraints_satisfied = self._count_satisfied_constraints(cells)
        analytics.constraints_total = self._count_total_constraints(cells)
        if analytics.constraints_total > 0:
            analytics.constraint_satisfaction_rate = (analytics.constraints_satisfied / analytics.constraints_total) * 100
        
        # Student schedule
        analytics.avg_gaps_per_day = self._calculate_avg_gaps(cells)
        analytics.max_consecutive_classes = self._calculate_max_consecutive(cells)
        days_used = set(cell.day for cell in cells)
        analytics.days_utilized = len(days_used)
        
        # Special classes
        special_subject_ids = [sc['subject_id'] for sc in self.special_classes]
        analytics.special_classes_assigned = sum(1 for cell in cells if cell.subject_id in special_subject_ids)
        analytics.special_classes_total = len(special_subject_ids)
        
        analytics.quality_score = self._calculate_quality_score(analytics)
        return analytics
    
    def _count_satisfied_constraints(self, cells) -> int:
        satisfied = 0
        faculty_slots = defaultdict(set)
        for cell in cells:
            if cell.faculty:
                faculty_slots[cell.faculty.id].add((cell.day, cell.period))
        for faculty_id, slots in faculty_slots.items():
            all_cells = [c for c in cells if c.faculty_id == faculty_id]
            if len(all_cells) == len(slots):
                satisfied += len(all_cells)
        return satisfied
    
    def _count_total_constraints(self, cells) -> int:
        unique_subjects = len(set(c.subject_id for c in cells if c.subject))
        return (len(cells) * 2) + unique_subjects
    
    def _calculate_avg_gaps(self, cells) -> float:
        day_periods = defaultdict(list)
        for cell in cells:
            day_periods[cell.day].append(cell.period)
        
        total_gaps = 0
        for day, periods in day_periods.items():
            periods_sorted = sorted(periods)
            if len(periods_sorted) > 1:
                for i in range(len(periods_sorted) - 1):
                    gap = periods_sorted[i + 1] - periods_sorted[i] - 1
                    total_gaps += gap
        return total_gaps / max(len(day_periods), 1)
    
    def _calculate_max_consecutive(self, cells) -> int:
        day_periods = defaultdict(list)
        for cell in cells:
            day_periods[cell.day].append(cell.period)
        
        max_consecutive = 0
        for day, periods in day_periods.items():
            periods_sorted = sorted(periods)
            current_consecutive = 1
            for i in range(len(periods_sorted) - 1):
                if periods_sorted[i + 1] == periods_sorted[i] + 1:
                    current_consecutive += 1
                    max_consecutive = max(max_consecutive, current_consecutive)
                else:
                    current_consecutive = 1
        return max_consecutive
    
    def _calculate_quality_score(self, analytics: TimetableAnalytics) -> float:
        score = 100.0
        score -= min(analytics.conflict_count * 5, 30)
        score -= min(analytics.faculty_workload_balance * 5, 25)
        constraint_bonus = (analytics.constraint_satisfaction_rate / 100) * 20
        score = score - 20 + constraint_bonus
        
        if analytics.room_utilization_percentage < 60:
            utilization_penalty = (60 - analytics.room_utilization_percentage) * 0.25
        elif analytics.room_utilization_percentage > 80:
            utilization_penalty = (analytics.room_utilization_percentage - 80) * 0.25
        else:
            utilization_penalty = 0
        score -= min(utilization_penalty, 15)
        
        gap_penalty = min(analytics.avg_gaps_per_day * 5, 10)
        score -= gap_penalty
        
        return max(0.0, min(100.0, score))
    
    def get_comparison_data(self) -> dict:
        """Get comparison data for all alternatives"""
        comparison = {
            'alternatives': [],
            'metrics_comparison': {
                'quality_scores': [],
                'conflict_counts': [],
                'workload_balance': [],
                'constraint_satisfaction': [],
                'room_utilization': [],
            },
            'recommendations': []
        }
        
        for timetable, analytics in self.alternatives:
            alt_data = {
                'timetable_id': timetable.id,
                'alternative_number': analytics.alternative_number,
                'title': timetable.title,
                'quality_score': analytics.quality_score,
                'conflict_count': analytics.conflict_count,
                'workload_balance': analytics.faculty_workload_balance,
                'constraint_satisfaction_rate': analytics.constraint_satisfaction_rate,
                'room_utilization_percentage': analytics.room_utilization_percentage,
                'avg_gaps_per_day': analytics.avg_gaps_per_day,
                'faculty_hours': analytics.faculty_utilization,
                'room_hours': analytics.room_utilization,
            }
            comparison['alternatives'].append(alt_data)
            
            comparison['metrics_comparison']['quality_scores'].append({
                'alternative': f"Alt {analytics.alternative_number}",
                'value': analytics.quality_score
            })
            comparison['metrics_comparison']['conflict_counts'].append({
                'alternative': f"Alt {analytics.alternative_number}",
                'value': analytics.conflict_count
            })
            comparison['metrics_comparison']['workload_balance'].append({
                'alternative': f"Alt {analytics.alternative_number}",
                'value': analytics.faculty_workload_balance
            })
            comparison['metrics_comparison']['constraint_satisfaction'].append({
                'alternative': f"Alt {analytics.alternative_number}",
                'value': analytics.constraint_satisfaction_rate
            })
            comparison['metrics_comparison']['room_utilization'].append({
                'alternative': f"Alt {analytics.alternative_number}",
                'value': analytics.room_utilization_percentage
            })
        
        comparison['recommendations'] = self._generate_recommendations()
        return comparison
    
    def _generate_recommendations(self) -> List[dict]:
        """Generate recommendations for HOD"""
        recommendations = []
        
        if not self.alternatives:
            return recommendations
        
        best_quality = max(self.alternatives, key=lambda x: x[1].quality_score)
        recommendations.append({
            'type': 'best_overall',
            'alternative': best_quality[1].alternative_number,
            'reason': f"Highest quality score ({best_quality[1].quality_score:.1f}/100)",
            'timetable_id': best_quality[0].id
        })
        
        least_conflicts = min(self.alternatives, key=lambda x: x[1].conflict_count)
        if least_conflicts[1].conflict_count == 0:
            recommendations.append({
                'type': 'zero_conflicts',
                'alternative': least_conflicts[1].alternative_number,
                'reason': "No conflicts detected",
                'timetable_id': least_conflicts[0].id
            })
        
        best_balance = min(self.alternatives, key=lambda x: x[1].faculty_workload_balance)
        recommendations.append({
            'type': 'best_balance',
            'alternative': best_balance[1].alternative_number,
            'reason': f"Best faculty workload balance (σ={best_balance[1].faculty_workload_balance:.2f})",
            'timetable_id': best_balance[0].id
        })
        
        return recommendations
