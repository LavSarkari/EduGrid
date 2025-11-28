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
                grid[cell.day][cell.period] = {
                    'subject': cell.subject.name if cell.subject else 'N/A',
                    'faculty': cell.faculty.name if cell.faculty else 'N/A',
                    'room': cell.room.code if cell.room else 'N/A',
                    'is_break': cell.is_break
                }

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
                'days': days,  # DYNAMIC - only used days
                'periods': periods  # DYNAMIC - only used periods
            },
            'grid': grid
        }

    @staticmethod
    def generate_pdf(data):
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
        
                    text = "-"
                row.append(text)
            table_data.append(row)
        
        # Dynamic column widths based on number of days
        num_days = len(days)
        period_col_width = 0.7 * inch
        # Distribute remaining width among day columns
        day_col_width = (10.5 * inch - period_col_width) / num_days
        col_widths = [period_col_width] + [day_col_width] * num_days
            
        table = Table(table_data, colWidths=col_widths)
        
        # Base table styling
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
        
        # Add colors based on cell type - TEXT COLORS ONLY
        for row_idx in range(1, len(table_data)):
            for col_idx in range(1, len(table_data[0])):
                cell_text = table_data[row_idx][col_idx]
                
                if cell_text == "RECESS":
                    # RECESS - Orange/Brown bold text
                    style_commands.append(('TEXTCOLOR', (col_idx, row_idx), (col_idx, row_idx), colors.HexColor('#d97706')))
                    style_commands.append(('FONTNAME', (col_idx, row_idx), (col_idx, row_idx), 'Helvetica-Bold'))
                elif cell_text != "-" and ('Lab' in cell_text or 'LAB' in cell_text):
                    # Lab classes - Green text
                    style_commands.append(('TEXTCOLOR', (col_idx, row_idx), (col_idx, row_idx), colors.HexColor('#059669')))
                # else: Regular classes keep default black text
        
        table.setStyle(TableStyle(style_commands))
        
        elements.append(table)
        
        elements.append(Spacer(1, 0.3*inch))
        footer_text = f"Generated by EduGrid | Status: {data['meta']['status']}"
        elements.append(Paragraph(footer_text, subtitle_style))
        
        doc.build(elements)
        buffer.seek(0)
        return buffer.getvalue()

    @staticmethod
    def generate_xlsx(data):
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
            ws.cell(row=p_idx, column=1, value=f'P{p}').alignment = center_align
            
            for d_idx, day in enumerate(days, start=2):
                cell_data = grid[day][p]
                cell = ws.cell(row=p_idx, column=d_idx)
                
                if cell_data:
                    if cell_data['is_break']:
                        cell.value = "RECESS"
                        cell.fill = PatternFill(start_color="FEF3C7", end_color="FEF3C7", fill_type="solid")
                    else:
                        cell.value = f"{cell_data['subject']}\\n{cell_data['faculty']}\\n{cell_data['room']}"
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
    def get_export_file(cls, timetable, format):
        """Get cached export file or generate new one"""
        # CACHE DISABLED FOR TESTING - always generate fresh
        # path = cls.get_export_path(timetable, format)
        # if default_storage.exists(path):
        #     return default_storage.open(path).read()
            
        data = cls.generate_json_schema(timetable)
        
        if format == 'pdf':
            content = cls.generate_pdf(data)
        elif format == 'xlsx':
            content = cls.generate_xlsx(data)
        else:
            raise ValueError(f"Unsupported format: {format}")
            
        # Skip saving to cache for now
        # default_storage.save(path, ContentFile(content))
        return content

    @classmethod
    def generate_bulk_zip(cls, timetables):
        """Generate ZIP containing all timetables"""
        buffer = BytesIO()
        with zipfile.ZipFile(buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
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
                
        buffer.seek(0)
        return buffer.getvalue()
