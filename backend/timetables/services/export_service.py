import os
import json
import hashlib
import zipfile
from datetime import datetime
from io import BytesIO
from django.conf import settings
from django.core.files.base import ContentFile
from django.core.files.storage import default_storage
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from ..models import Timetable, TimetableCell

class TimetableExportService:
    EXPORT_DIR = 'exports'

    @staticmethod
    def get_export_path(timetable, format):
        """Generate a unique file path for the export based on content hash"""
        content_str = f"{timetable.id}-{timetable.updated_at}-{format}"
        content_hash = hashlib.md5(content_str.encode()).hexdigest()
        filename = f"timetable_{timetable.id}_{content_hash}.{format}"
        return os.path.join(TimetableExportService.EXPORT_DIR, filename)

    @staticmethod
    def generate_json_schema(timetable):
        """Generate a standardized JSON representation of the timetable"""
        cells = TimetableCell.objects.filter(timetable=timetable).select_related(
            'subject', 'faculty', 'room'
        ).order_by('day', 'period')

        # DYNAMIC: Only include days and periods that have data
        used_days = set()
        used_periods = set()
        
        for cell in cells:
            used_days.add(cell.day)
            used_periods.add(cell.period)
        
        # Sort days in week order
        day_order = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
        days = [d for d in day_order if d in used_days]
        periods = sorted(list(used_periods))
        
        grid = {day: {p: None for p in periods} for day in days}
        
        for cell in cells:
            if cell.day in days and cell.period in periods:
                # Extract data safely
                subject_name = 'N/A'
                faculty_name = 'N/A'
                room_code = 'N/A'
                
                if cell.subject:
                    subject_name = getattr(cell.subject, 'name', str(cell.subject))
                
                if cell.faculty:
                    faculty_name = getattr(cell.faculty, 'name', str(cell.faculty))
                
                if cell.room:
                    room_code = getattr(cell.room, 'code', getattr(cell.room, 'name', str(cell.room)))
                
                cell_data = {
                    'subject': subject_name,
                    'faculty': faculty_name,
                    'room': room_code,
                    'is_break': cell.is_break,
                    'is_elective': cell.is_elective,
                    'basket_id': getattr(cell, 'basket_id', None)
                }
                
                if grid[cell.day][cell.period] is None:
                    grid[cell.day][cell.period] = []
                    
                grid[cell.day][cell.period].append(cell_data)

        # Extract period timings if available
        period_timings = {}
        if hasattr(timetable, 'config') and timetable.config:
            if isinstance(timetable.config, str):
                try:
                    config = json.loads(timetable.config)
                    period_timings = config.get('period_timings', {})
                except:
                    pass
            elif isinstance(timetable.config, dict):
                 period_timings = timetable.config.get('period_timings', {})

        # Ensure period keys are integers
        try:
             period_timings = {int(k): v for k, v in period_timings.items()}
        except:
             pass

        return {
            'meta': {
                'id': timetable.id,
                'title': f"Timetable - {timetable.batch.code}",
                'subtitle': f"Semester {timetable.semester} | Generated on {datetime.now().strftime('%B %d, %Y')}",
                'batch': timetable.batch.code,
                'semester': timetable.semester,
                'status': timetable.status,
                'generated_at': datetime.now().isoformat()
            },
            'structure': {
                'days': days,
                'periods': periods,
                'timings': period_timings
            },
            'grid': grid
        }

    @staticmethod
    def generate_pdf(data, show_room=True):
        """Render PDF from JSON schema"""
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=landscape(A4),
                              rightMargin=30, leftMargin=30,
                              topMargin=30, bottomMargin=30)
        
        elements = []
        styles = getSampleStyleSheet()
        
        title_style = ParagraphStyle('CustomTitle', parent=styles['Heading1'], 
                                     fontSize=16, alignment=TA_CENTER, spaceAfter=12)
        elements.append(Paragraph(data['meta']['title'], title_style))
        
        subtitle_style = ParagraphStyle('CustomSubtitle', parent=styles['Normal'], 
                                        fontSize=10, textColor=colors.HexColor('#6b7280'), 
                                        alignment=TA_CENTER, spaceAfter=20)
        elements.append(Paragraph(data['meta']['subtitle'], subtitle_style))
        
        days = data['structure']['days']
        periods = data['structure']['periods']
        grid = data['grid']
        
        table_data = [['Period'] + days]
        
        # Build rows with smart period numbering (P1, P2, P3, RECESS, P4, P5...)
        period_counter = 1
        for p in periods:
            # Check if this period is RECESS across all days
            is_recess_row = all(
                grid[day].get(p) and all(c['is_break'] for c in grid[day][p])
                for day in days
            )
            
            # Use "RECESS" as label if break, else use sequential counter
            if is_recess_row:
                row_label = "RECESS"
                # Don't increment counter for RECESS
            else:
                row_label = f'P{period_counter}'
                
                # Append timing if available
                timing = data['structure'].get('timings', {}).get(p)
                if timing:
                    row_label += f"\n{timing}"
                
                period_counter += 1
            
            row = [row_label]
            
            for day in days:
                cell_list = grid[day].get(p)
                if cell_list:
                    # Check if all are breaks (rare, but handle consistency)
                    if all(c['is_break'] for c in cell_list):
                        text = "RECESS"
                    else:
                        items = []
                        for cell in cell_list:
                            if cell['is_break']:
                                items.append("RECESS")
                            else:
                                item_text = f"{cell['subject']}"
                                if cell.get('is_elective'):
                                    item_text += f" (Elec)"
                                item_text += f"\n{cell['faculty']}"
                                if show_room:
                                    item_text += f"\n[{cell['room']}]"
                                items.append(item_text)
                        
                        # Join multiple items with a divider
                        text = "\n---\n".join(items)
                else:
                    text = "-"
                row.append(text)
            table_data.append(row)
        
        # Dynamic column widths
        num_days = len(days)
        period_col_width = 0.7 * inch
        day_col_width = (10.5 * inch - period_col_width) / num_days
        col_widths = [period_col_width] + [day_col_width] * num_days
            
        table = Table(table_data, colWidths=col_widths)
        
        # Base styling
        style_commands = [
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3b82f6')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('BOX', (0, 0), (-1, -1), 1, colors.black),
            ('FONTSIZE', (0, 0), (-1, -1), 8),
            ('LEFTPADDING', (0, 0), (-1, -1), 6),
            ('RIGHTPADDING', (0, 0), (-1, -1), 6),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ]
        
        # Add text colors based on content AND merge consecutive identical cells
        # We need to iterate column by column to find vertical merges
        
        # 1. Text Colors
        for row_idx in range(1, len(table_data)):
            for col_idx in range(1, len(table_data[0])):
                cell_text = table_data[row_idx][col_idx]
                
                if cell_text == "RECESS":
                    # RECESS - Bold orange/brown text
                    style_commands.append(('TEXTCOLOR', (col_idx, row_idx), (col_idx, row_idx), colors.HexColor('#d97706')))
                    style_commands.append(('FONTNAME', (col_idx, row_idx), (col_idx, row_idx), 'Helvetica-Bold'))
                elif cell_text != "-" and ('Lab' in cell_text or 'LAB' in cell_text):
                    # Lab classes - Green text
                    style_commands.append(('TEXTCOLOR', (col_idx, row_idx), (col_idx, row_idx), colors.HexColor('#059669')))

        # 2. Vertical Merging (SPAN)
        # Iterate over each column (days)
        for col_idx in range(1, len(table_data[0])):
            start_row = 1
            while start_row < len(table_data):
                current_text = table_data[start_row][col_idx]
                
                # If empty or placeholder, don't merge (unless you want to merge empty blocks too)
                if current_text == "-":
                    start_row += 1
                    continue

                # Look ahead for identical cells
                end_row = start_row
                while end_row + 1 < len(table_data):
                    next_text = table_data[end_row + 1][col_idx]
                    if next_text == current_text:
                        end_row += 1
                    else:
                        break
                
                # If we found a sequence > 1, merge it
                if end_row > start_row:
                    style_commands.append(('SPAN', (col_idx, start_row), (col_idx, end_row)))
                
                # Move to the next block
                start_row = end_row + 1
        
        table.setStyle(TableStyle(style_commands))
        elements.append(table)
        
        elements.append(Spacer(1, 0.3*inch))
        footer_text = f"Generated by EduGrid | Status: {data['meta']['status']}"
        elements.append(Paragraph(footer_text, subtitle_style))
        
        doc.build(elements)
        buffer.seek(0)
        return buffer.getvalue()

    @staticmethod
    def generate_xlsx(data, show_room=True):
        """Render Excel from JSON schema"""
        wb = Workbook()
        ws = wb.active
        ws.title = "Timetable"
        
        header_font = Font(bold=True, color="FFFFFF")
        header_fill = PatternFill(start_color="4F46E5", end_color="4F46E5", fill_type="solid")
        center_align = Alignment(horizontal='center', vertical='center', wrap_text=True)
        thin_border = Border(left=Side(style='thin'), right=Side(style='thin'), 
                            top=Side(style='thin'), bottom=Side(style='thin'))
        
        ws.merge_cells('A1:G1')
        ws['A1'] = data['meta']['title']
        ws['A1'].font = Font(bold=True, size=14)
        ws['A1'].alignment = center_align
        
        ws.merge_cells('A2:G2')
        ws['A2'] = data['meta']['subtitle']
        ws['A2'].font = Font(italic=True, size=10, color="6B7280")
        ws['A2'].alignment = center_align
        
        days = data['structure']['days']
        periods = data['structure']['periods']
        grid = data['grid']
        
        ws['A4'] = 'Period'
        ws['A4'].fill = header_fill
        ws['A4'].font = header_font
        ws['A4'].alignment = center_align
        
        for idx, day in enumerate(days, start=2):
            cell = ws.cell(row=4, column=idx)
            cell.value = day
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = center_align
            
        for p_idx, p in enumerate(periods, start=5):
            label = f'P{p}'
            timing = data['structure'].get('timings', {}).get(p)
            if timing:
                label += f"\n{timing}"
            ws.cell(row=p_idx, column=1, value=label).alignment = center_align
            
            for d_idx, day in enumerate(days, start=2):
                cell_list = grid[day].get(p)
                cell = ws.cell(row=p_idx, column=d_idx)
                
                if cell_list:
                    # Check for break
                    if all(c['is_break'] for c in cell_list):
                        cell.value = "RECESS"
                    else:
                        items = []
                        for c in cell_list:
                            text = f"{c['subject']}"
                            if c.get('is_elective'):
                                text += " (Elec)"
                            text += f"\n{c['faculty']}"
                            if show_room:
                                text += f"\n[{c['room']}]"
                            items.append(text)
                        
                        cell.value = "\n-----------------\n".join(items)
                else:
                    cell.value = "-"
                
                cell.alignment = center_align
                cell.border = thin_border
                
        ws.column_dimensions['A'].width = 10
        for col in range(2, 9):
            ws.column_dimensions[get_column_letter(col)].width = 25
            
        buffer = BytesIO()
        wb.save(buffer)
        buffer.seek(0)
        return buffer.getvalue()

    @classmethod
    def get_export_file(cls, timetable, format, show_room=True):
        """Get cached export file or generate new one"""
        # Cache disabled - always generate fresh
        data = cls.generate_json_schema(timetable)
        
        if format == 'pdf':
            content = cls.generate_pdf(data, show_room=show_room)
        elif format == 'xlsx':
            content = cls.generate_xlsx(data, show_room=show_room)
        else:
            raise ValueError(f"Unsupported format: {format}")
            
        return content

    @classmethod
    def generate_bulk_zip(cls, timetables):
        """Generate ZIP containing all timetables + teacher schedules + lab schedules"""
        buffer = BytesIO()
        with zipfile.ZipFile(buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
            # 1. Batch Timetables
            for timetable in timetables:
                year = f"Year {timetable.batch.year}" if timetable.batch.year else "Unknown Year"
                section = timetable.batch.section or "No Section"
                filename = f"{timetable.batch.code}_Semester{timetable.semester}.pdf"
                
                pdf_content = cls.get_export_file(timetable, 'pdf')
                zip_path = f"batches/{year}/{section}/{filename}"
                zip_file.writestr(zip_path, pdf_content)
                
                xlsx_content = cls.get_export_file(timetable, 'xlsx')
                xlsx_filename = filename.replace('.pdf', '.xlsx')
                zip_path_xlsx = f"batches/{year}/{section}/{xlsx_filename}"
                zip_file.writestr(zip_path_xlsx, xlsx_content)
            
            # 2. Teacher Timetables
            teacher_schedules = cls._generate_teacher_schedules(timetables)
            for teacher_name, schedule_data in teacher_schedules.items():
                safe_name = teacher_name.replace('/', '-').replace('\\', '-')
                
                pdf_content = cls.generate_pdf(schedule_data)
                zip_file.writestr(f"teachers/{safe_name}.pdf", pdf_content)
                
                xlsx_content = cls.generate_xlsx(schedule_data)
                zip_file.writestr(f"teachers/{safe_name}.xlsx", xlsx_content)
            
            # 3. Lab/Room Timetables
            lab_schedules = cls._generate_lab_schedules(timetables)
            for lab_name, schedule_data in lab_schedules.items():
                safe_name = lab_name.replace('/', '-').replace('\\', '-')
                
                pdf_content = cls.generate_pdf(schedule_data)
                zip_file.writestr(f"labs/{safe_name}.pdf", pdf_content)
                
                xlsx_content = cls.generate_xlsx(schedule_data)
                zip_file.writestr(f"labs/{safe_name}.xlsx", xlsx_content)
                
        buffer.seek(0)
        return buffer.getvalue()
    
    @classmethod
    def _generate_teacher_schedules(cls, timetables):
        """Generate teacher-wise schedules from all timetables"""
        from collections import defaultdict
        teacher_data = defaultdict(lambda: defaultdict(dict))
        
        # Collect all cells for each teacher
        for timetable in timetables:
            cells = TimetableCell.objects.filter(timetable=timetable).select_related(
                'subject', 'faculty', 'room', 'timetable__batch'
            )
            
            for cell in cells:
                if cell.faculty and not cell.is_break:
                    teacher_name = cell.faculty.name
                    day = cell.day
                    period = cell.period
                    
                    # Store which batch this teacher teaches
                    teacher_data[teacher_name][day][period] = {
                        'subject': cell.subject.name if cell.subject else 'N/A',
                        'batch': timetable.batch.code,
                        'room': cell.room.code if cell.room else 'N/A',
                        'is_break': False
                    }
        
        # Convert to export format
        schedules = {}
        for teacher_name, days_data in teacher_data.items():
            # Determine dynamic days and periods
            days = sorted(set(days_data.keys()), key=lambda d: ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'].index(d))
            periods = sorted(set(p for day_periods in days_data.values() for p in day_periods.keys()))
            
            grid = {day: {p: None for p in periods} for day in days}
            for day, periods_dict in days_data.items():
                for period, data in periods_dict.items():
                    grid[day][period] = [{
                        'subject': data['subject'],
                        'faculty': data['batch'],  # Show batch instead of faculty name
                        'room': data['room'],
                        'is_break': data['is_break']
                    }]
            
            schedules[teacher_name] = {
                'meta': {
                    'title': f"Teacher Schedule - {teacher_name}",
                    'subtitle': f"Generated on {datetime.now().strftime('%B %d, %Y')}",
                    'status': 'APPROVED'
                },
                'structure': {'days': days, 'periods': periods},
                'grid': grid
            }
        
        return schedules
    
    @classmethod
    def _generate_lab_schedules(cls, timetables):
        """Generate lab/room-wise schedules from all timetables"""
        from collections import defaultdict
        lab_data = defaultdict(lambda: defaultdict(dict))
        
        # Collect all cells for each lab
        for timetable in timetables:
            cells = TimetableCell.objects.filter(timetable=timetable).select_related(
                'subject', 'faculty', 'room', 'timetable__batch'
            )
            
            for cell in cells:
                if cell.room and not cell.is_break:
                    lab_name = cell.room.code
                    day = cell.day
                    period = cell.period
                    
                    # Store which batch uses this lab
                    lab_data[lab_name][day][period] = {
                        'subject': cell.subject.name if cell.subject else 'N/A',
                        'batch': timetable.batch.code,
                        'faculty': cell.faculty.name if cell.faculty else 'N/A',
                        'is_break': False
                    }
        
        # Convert to export format
        schedules = {}
        for lab_name, days_data in lab_data.items():
            # Determine dynamic days and periods
            days = sorted(set(days_data.keys()), key=lambda d: ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'].index(d))
            periods = sorted(set(p for day_periods in days_data.values() for p in day_periods.keys()))
            
            grid = {day: {p: None for p in periods} for day in days}
            for day, periods_dict in days_data.items():
                for period, data in periods_dict.items():
                    grid[day][period] = [{
                        'subject': f"{data['batch']} - {data['subject']}",  # Show batch + subject
                        'faculty': data['faculty'],
                        'room': '',  # Room is already the lab name
                        'is_break': data['is_break']
                    }]
            
            schedules[lab_name] = {
                'meta': {
                    'title': f"Lab Schedule - {lab_name}",
                    'subtitle': f"Generated on {datetime.now().strftime('%B %d, %Y')}",
                    'status': 'APPROVED'
                },
                'structure': {'days': days, 'periods': periods},
                'grid': grid
            }
        
        return schedules
