from collections import defaultdict
from ..models import Timetable, TimetableCell

class AnalyticsService:
    @staticmethod
    def get_analytics(timetable_id):
        timetable = Timetable.objects.get(id=timetable_id)
        cells = TimetableCell.objects.filter(timetable=timetable)
        
        return {
            'faculty_workload': AnalyticsService._calculate_faculty_workload(cells),
            'room_utilization': AnalyticsService._calculate_room_utilization(cells),
            'subject_distribution': AnalyticsService._calculate_subject_distribution(cells),
            'overall_stats': AnalyticsService._calculate_overall_stats(timetable, cells)
        }

    @staticmethod
    def _calculate_faculty_workload(cells):
        workload = defaultdict(int)
        for cell in cells:
            if cell.faculty and not cell.is_break:
                # Assuming each period is 1 hour for simplicity, or just counting periods
                workload[cell.faculty.name] += 1
        
        # Convert to list of dicts for frontend
        return [{'name': name, 'classes': count} for name, count in workload.items()]

    @staticmethod
    def _calculate_room_utilization(cells):
        utilization = defaultdict(int)
        for cell in cells:
            if cell.room and not cell.is_break:
                utilization[cell.room.code] += 1
        
        return [{'name': code, 'classes': count} for code, count in utilization.items()]

    @staticmethod
    def _calculate_subject_distribution(cells):
        distribution = defaultdict(int)
        for cell in cells:
            if cell.subject and not cell.is_break:
                distribution[cell.subject.name] += 1
        
        return [{'name': name, 'value': count} for name, count in distribution.items()]

    @staticmethod
    def _calculate_overall_stats(timetable, cells):
        total_classes = cells.filter(is_break=False).count()
        # Simple conflict count (placeholder - real conflict detection is complex)
        # For now, just return basic counts
        
        return {
            'total_classes': total_classes,
            'total_periods': cells.count(),
            'batch': f"{timetable.batch.code} - {timetable.batch.program}"
        }
