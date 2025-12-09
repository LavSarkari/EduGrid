
from reportlab.lib import colors
from reportlab.lib.pagesizes import A2, landscape
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, cm
from io import BytesIO
from collections import defaultdict
from ..models import Timetable, TimetableCell


class UnifiedMasterExportService:
    def __init__(self):
        self.matrix = defaultdict(lambda: defaultdict(list))
        self.legend = {}
        # Full potential range
        self.all_days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat']
        self.all_periods = [1, 2, 3, 4, 5, 6, 7, 8]
        
        # Effective range (will be filtered)
        self.days = []
        self.periods = []
        
    def generate_master_pdf(self):
        """
        Generates a single-sheet unified master timetable PDF
        """
        # 1. Fetch Data
        self._fetch_and_aggregate_data()
        
        # 2. Dynamic Filtering: Remove empty days/periods
        self.days = [d for d in self.all_days if any(self.matrix[d][p] for p in self.all_periods)]
        self.periods = [p for p in self.all_periods if any(self.matrix[d][p] for d in self.all_days)]
        
        if not self.days: self.days = ['Mon'] # Fallback
        if not self.periods: self.periods = [1] # Fallback
        
        # 3. Fetch University Info (assuming single university context or first available)
        uni_name = "Unified Master Timetable"
        try:
            from universities.models import University
            university = University.objects.first()
            if university:
                uni_name = f"{university.name} – Master Timetable"
        except ImportError:
            pass

        # 4. Setup PDF Buffer
        buffer = BytesIO()
        
        # Calculate dynamic height based on data volume
        total_height_cm = 8 # Header/Footer margin
        
        for day in self.days:
            max_entries = 0
            for p in self.periods:
                max_entries = max(max_entries, len(self.matrix[day][p]))
            
            # Minimum 3cm per day, plus space for entries
            # Heuristic: 1.2cm per stacked entry
            day_height = max(3, max_entries * 1.2)
            total_height_cm += day_height
            
        # Add legend height
        legend_rows = len(self.legend) // 4 + 1
        total_height_cm += legend_rows * 0.8 + 5 # +5 for legend header/spacing
        
        # Dynamic Width: 3cm (Day Col) + N * 8cm (Period Cols)
        # If fewer periods, we can make columns wider to fill A2, or just fit content
        # Let's stick to a readable width per period.
        col_width_per_period = 9 * cm
        page_width = (4 * cm) + (len(self.periods) * col_width_per_period) + (5 * cm) # Margins
        
        # Ensure at least A2 width if small
        page_width = max(page_width, 60*cm)
        page_height = max(50 * cm, total_height_cm * cm)
        
        custom_page_size = (page_width, page_height)
        
        doc = SimpleDocTemplate(
            buffer,
            pagesize=custom_page_size,
            rightMargin=1*cm,
            leftMargin=1*cm,
            topMargin=1*cm,
            bottomMargin=1*cm
        )
        
        elements = []
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'Title',
            parent=styles['Heading1'],
            fontSize=24,
            alignment=1, # Center
            spaceAfter=20
        )
        
        elements.append(Paragraph(uni_name, title_style))
        # Optional Subtitle
        elements.append(Paragraph("Institute Level Schedule", ParagraphStyle('Sub', parent=styles['Normal'], alignment=1, fontSize=14)))
        elements.append(Spacer(1, 20))
        
        # 5. Build Table Data
        table_data = self._build_table_data()
        
        # 6. Create Table
        col_widths = [3*cm] + [col_width_per_period] * len(self.periods)
        
        t = Table(table_data, colWidths=col_widths, repeatRows=1)
        
        # 7. Styling
        t.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.navy),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 14),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (0, -1), colors.lavender), # Day column
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTNAME', (0, 1), (0, -1), 'Helvetica-Bold'), # Day names
            ('FONTSIZE', (0, 1), (-1, -1), 10),
            ('LEFTPADDING', (0, 0), (-1, -1), 6),
            ('RIGHTPADDING', (0, 0), (-1, -1), 6),
        ]))
        
        elements.append(t)
        elements.append(Spacer(1, 30))
        
        # 8. Add Legend
        elements.append(Paragraph("<b>Subject Legend</b>", styles['Heading2']))
        elements.append(Spacer(1, 10))
        
        legend_data = self._build_legend_table_data()
        if legend_data:
            # Legend table width should span mostly full page
            # Distribute 4 cols evenly
            avail_width = page_width - 4*cm
            legend_col_w = avail_width / 4
            
            legend_table = Table(legend_data, colWidths=[legend_col_w]*4)
            legend_table.setStyle(TableStyle([
                 ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                 ('FONTSIZE', (0, 0), (-1, -1), 9),
                 ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                 ('PADDING', (0, 0), (-1, -1), 4),
            ]))
            elements.append(legend_table)
        
        # Build PDF
        doc.build(elements)
        buffer.seek(0)
        return buffer
    
    def _fetch_and_aggregate_data(self):
        # Fetch ALL approved timetables
        timetables = Timetable.objects.filter(status='APPROVED').select_related('batch', 'batch__department', 'batch__course')
        
        for timetable in timetables:
            batch = timetable.batch
            dept_code = batch.department.code if batch.department else "GEN"
            
            cells = TimetableCell.objects.filter(timetable=timetable).select_related('subject', 'room')
            
            for cell in cells:
                if not cell.subject:
                    continue
                    
                # Format: (Year-Section-Subject-Room-Dept)
                # Example: (3-A-CS301 [LT1]-CSE)
                subject_code = cell.subject.code
                room_code = f" [{cell.room.code}]" if cell.room else ""
                entry_text = f"({batch.year}-{batch.section}-{subject_code}{room_code}-{dept_code})"
                
                # Add to matrix
                self.matrix[cell.day][cell.period].append(entry_text)
                
                # Add to legend
                if subject_code not in self.legend:
                    self.legend[subject_code] = {
                        'name': cell.subject.name,
                        'dept': dept_code
                    }
    
    def _build_table_data(self):
        # Header Row
        data = [['Day / Period'] + [f'Lecture {p}' for p in self.periods]]
        
        for day in self.days:
            row = [day]
            for p in self.periods:
                entries = self.matrix[day][p]
                
                if entries:
                    # Sort logic: Extract Dept (last part) then Year (first part)
                    # (3-A-CS301-CSE)
                    def sort_key(s):
                        parts = s.strip("()").split("-")
                        if len(parts) >= 4:
                            return (parts[3], parts[0], parts[1]) # Dept, Year, Section
                        return s
                    
                    entries.sort(key=sort_key)
                    
                    # Join with newlines
                    cell_content = "\n".join(entries)
                else:
                    cell_content = ""
                    
                row.append(Paragraph(cell_content.replace("\n", "<br/>"), ParagraphStyle('Cell', fontSize=9, leading=11)))
            data.append(row)
            
        return data

    def _build_legend_table_data(self):
        # 4 Columns of definitions
        sorted_codes = sorted(self.legend.keys())
        rows = []
        current_row = []
        
        for code in sorted_codes:
            info = self.legend[code]
            # Format: SubjectCode -> Full Name (Dept)
            text = f"<b>{code}</b> → {info['name']} ({info['dept']})"
            current_row.append(Paragraph(text, ParagraphStyle('Legend', fontSize=9)))
            
            if len(current_row) == 4:
                rows.append(current_row)
                current_row = []
        
        if current_row:
            # Fill remaining cells
            while len(current_row) < 4:
                current_row.append("")
            rows.append(current_row)
            
        return rows
