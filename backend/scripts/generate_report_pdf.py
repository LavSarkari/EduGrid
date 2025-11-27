"""
Generate Professional PDF Report from PROJECT_REPORT.md
Uses ReportLab for PDF generation with custom styling
Fixed to properly handle markdown formatting
"""

import os
import re
from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, cm
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle
)
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor


class NumberedCanvas(canvas.Canvas):
    """Custom canvas for page numbers and headers/footers"""
    
    def __init__(self, *args, **kwargs):
        canvas.Canvas.__init__(self, *args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_number(num_pages)
            canvas.Canvas.showPage(self)
        canvas.Canvas.save(self)

    def draw_page_number(self, page_count):
        """Draw page number and footer"""
        self.setFont("Helvetica", 9)
        self.setFillColor(colors.grey)
        
        # Page number
        page_num = f"Page {self._pageNumber} of {page_count}"
        self.drawRightString(A4[0] - 1*cm, 1*cm, page_num)
        
        # Footer text
        self.drawString(1*cm, 1*cm, "EduGrid - Smart Timetable Scheduler | SIH 2025")
        
        # Header line
        self.setStrokeColor(HexColor("#2563eb"))
        self.setLineWidth(2)
        self.line(1*cm, A4[1] - 1.5*cm, A4[0] - 1*cm, A4[1] - 1.5*cm)


def create_styles():
    """Create custom paragraph styles"""
    styles = getSampleStyleSheet()
    
    # Title Page Styles
    styles.add(ParagraphStyle(
        name='TitleMain',
        parent=styles['Heading1'],
        fontSize=32,
        textColor=HexColor("#1e40af"),
        spaceAfter=12,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    ))
    
    styles.add(ParagraphStyle(
        name='TitleSub',
        parent=styles['Heading2'],
        fontSize=20,
        textColor=HexColor("#3b82f6"),
        spaceAfter=30,
        alignment=TA_CENTER,
        fontName='Helvetica'
    ))
    
    styles.add(ParagraphStyle(
        name='TitleInfo',
        parent=styles['Normal'],
        fontSize=12,
        textColor=colors.black,
        spaceAfter=8,
        alignment=TA_CENTER,
        fontName='Helvetica'
    ))
    
    # Content Styles
    styles.add(ParagraphStyle(
        name='Heading1Custom',
        parent=styles['Heading1'],
        fontSize=18,
        textColor=HexColor("#1e40af"),
        spaceAfter=12,
        spaceBefore=20,
        fontName='Helvetica-Bold',
        borderWidth=2,
        borderColor=HexColor("#3b82f6"),
        borderPadding=8,
        backColor=HexColor("#eff6ff")
    ))
    
    styles.add(ParagraphStyle(
        name='Heading2Custom',
        parent=styles['Heading2'],
        fontSize=14,
        textColor=HexColor("#2563eb"),
        spaceAfter=10,
        spaceBefore=15,
        fontName='Helvetica-Bold'
    ))
    
    styles.add(ParagraphStyle(
        name='Heading3Custom',
        parent=styles['Heading3'],
        fontSize=12,
        textColor=HexColor("#3b82f6"),
        spaceAfter=8,
        spaceBefore=12,
        fontName='Helvetica-Bold'
    ))
    
    styles.add(ParagraphStyle(
        name='CustomBodyText',
        parent=styles['Normal'],
        fontSize=10,
        textColor=colors.black,
        spaceAfter=6,
        alignment=TA_JUSTIFY,
        fontName='Helvetica'
    ))
    
    styles.add(ParagraphStyle(
        name='CodeBlock',
        parent=styles['Code'],
        fontSize=8,
        textColor=HexColor("#1f2937"),
        spaceAfter=10,
        spaceBefore=10,
        backColor=HexColor("#f3f4f6"),
        borderWidth=1,
        borderColor=HexColor("#d1d5db"),
        borderPadding=10,
        fontName='Courier',
        leftIndent=10,
        rightIndent=10
    ))
    
    styles.add(ParagraphStyle(
        name='BulletPoint',
        parent=styles['Normal'],
        fontSize=10,
        textColor=colors.black,
        spaceAfter=4,
        leftIndent=20,
        fontName='Helvetica'
    ))
    
    return styles


def convert_markdown_to_html(text):
    """Convert markdown formatting to ReportLab HTML"""
    if not text:
        return ""
    
    # Remove HTML br tags (not supported in ReportLab properly)
    text = text.replace('<br>', ' ')
    text = text.replace('<br/>', ' ')
    text = text.replace('<br />', ' ')
    
    # Convert **bold** to <b>bold</b>
    text = re.sub(r'\*\*([^\*]+)\*\*', r'<b>\1</b>', text)
    
    # Convert *italic* to <i>italic</i>
    text = re.sub(r'(?<!\*)\*([^\*]+)\*(?!\*)', r'<i>\1</i>', text)
    
    # Convert `code` to courier font
    text = re.sub(r'`([^`]+)`', r'<font name="Courier">\1</font>', text)
    
    # Remove remaining markdown artifacts
    text = text.replace('\\n', ' ')
    
    return text


def parse_markdown_to_pdf_elements(md_file_path, styles):
    """Parse markdown file and convert to ReportLab elements"""
    
    with open(md_file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    elements = []
    lines = content.split('\n')
    
    i = 0
    in_code_block = False
    code_lines = []
    code_language = ""
    in_table = False
    table_data = []
    skip_mermaid = False
    
    while i < len(lines):
        line = lines[i].rstrip()
        
        # Skip first title page (we'll create custom one)
        if i == 0 and line.startswith('# '):
            i += 1
            continue
        
        # Code blocks
        if line.startswith('```'):
            if in_code_block:
                # End code block
                if not skip_mermaid and code_lines:
                    code_text = '\n'.join(code_lines)
                    if code_text.strip():
                        # Limit code block size
                        if len(code_text) > 1500:
                            code_text = code_text[:1500] + '\n... (truncated)'
                        elements.append(Paragraph(
                            f'<font name="Courier" size="7">{escape_html(code_text)}</font>',
                            styles['CodeBlock']
                        ))
                        elements.append(Spacer(1, 0.1*inch))
                code_lines = []
                in_code_block = False
                skip_mermaid = False
            else:
                # Start code block
                code_language = line[3:].strip()
                if code_language == 'mermaid':
                    skip_mermaid = True
                    elements.append(Paragraph(
                        '<i>[Diagram: System Architecture - See online documentation for visual diagram]</i>',
                        styles['CustomBodyText']
                    ))
                    elements.append(Spacer(1, 0.1*inch))
                in_code_block = True
            i += 1
            continue
        
        if in_code_block:
            if not skip_mermaid:
                code_lines.append(line)
            i += 1
            continue
        
        # Tables
        if '|' in line and line.strip().startswith('|'):
            if not in_table:
                in_table = True
                table_data = []
            
            # Parse table row
            cells = [cell.strip() for cell in line.split('|')[1:-1]]
            table_data.append(cells)
            i += 1
            continue
        else:
            if in_table:
                # End of table - create table element
                if len(table_data) > 2:  # Has header + separator + data
                    # Remove separator row
                    header = table_data[0]
                    data_rows = [row for row in table_data[2:] if any(cell.strip() for cell in row)]
                    
                    if data_rows:
                        table = create_styled_table([header] + data_rows, styles)
                        elements.append(table)
                        elements.append(Spacer(1, 0.2*inch))
                
                in_table = False
                table_data = []
        
        # Headings
        if line.startswith('# '):
            text = line[2:].strip()
            # Remove emojis
            text = re.sub(r'[📋🎯💡🏗️🚀📊🎓🔒📚🔬🌟🚧🤝📝📞📜]', '', text).strip()
            if text and text != '---':
                elements.append(PageBreak())
                elements.append(Paragraph(text, styles['Heading1Custom']))
                elements.append(Spacer(1, 0.1*inch))
        
        elif line.startswith('## '):
            text = line[3:].strip()
            text = re.sub(r'[📋🎯💡🏗️🚀📊🎓🔒📚🔬🌟🚧🤝📝📞📜✅❌⚠️]', '', text).strip()
            if text and text != '---':
                elements.append(Spacer(1, 0.15*inch))
                elements.append(Paragraph(text, styles['Heading2Custom']))
        
        elif line.startswith('### '):
            text = line[4:].strip()
            text = re.sub(r'[📋🎯💡🏗️🚀📊🎓🔒📚🔬🌟🚧🤝📝📞📜✅❌⚠️]', '', text).strip()
            if text and text != '---':
                elements.append(Paragraph(text, styles['Heading3Custom']))
        
        elif line.startswith('#### '):
            text = line[5:].strip()
            text = re.sub(r'[📋🎯💡🏗️🚀📊🎓🔒📚🔬🌟🚧🤝📝📞📜✅❌⚠️]', '', text).strip()
            if text:
                # Convert markdown formatting
                text = convert_markdown_to_html(text)
                elements.append(Paragraph(f'<b>{text}</b>', styles['CustomBodyText']))
        
        # Horizontal rules
        elif line.strip() == '---':
            elements.append(Spacer(1, 0.1*inch))
        
        # Bullet points
        elif line.startswith('- ') or line.startswith('* ') or line.startswith('• '):
            text = line[2:].strip() if line.startswith(('- ', '* ')) else line[1:].strip()
            # Remove emojis
            text = re.sub(r'[✅❌⚠️✓✗◆▪]', '', text).strip()
            # Convert markdown
            text = convert_markdown_to_html(text)
            if text:
                para = Paragraph(f'• {text}', styles['BulletPoint'])
                elements.append(para)
        
        # Numbered lists
        elif re.match(r'^\d+\.', line):
            text = re.sub(r'^\d+\.\s*', '', line).strip()
            text = re.sub(r'[✅❌⚠️]', '', text).strip()
            text = convert_markdown_to_html(text)
            if text:
                match = re.match(r'^(\d+)\.', line)
                num = match.group(1) if match else '1'
                para = Paragraph(f'{num}. {text}', styles['BulletPoint'])
                elements.append(para)
        
        # Regular paragraphs
        elif line.strip():
            text = line.strip()
            # Skip links and certain patterns
            if text.startswith('[') or text.startswith('<!--'):
                i += 1
                continue
            
            if not text.startswith('```') and not text.startswith('|'):
                # Remove emojis
                text = re.sub(r'[📋🎯💡🏗️🚀📊🎓🔒📚🔬🌟🚧🤝📝📞📜✅❌⚠️]', '', text)
                # Convert markdown formatting
                text = convert_markdown_to_html(text)
                if text.strip():
                    elements.append(Paragraph(text, styles['CustomBodyText']))
        
        i += 1
    
    return elements


def create_styled_table(data, styles):
    """Create a styled table"""
    
    # Convert data to Paragraph objects for better formatting
    formatted_data = []
    for i, row in enumerate(data):
        formatted_row = []
        for cell in row:
            # Remove checkmarks and emojis
            cell = re.sub(r'[✅❌⚠️✓✗]', '', cell).strip()
            # Convert markdown
            cell = convert_markdown_to_html(cell)
            if i == 0:  # Header
                formatted_row.append(Paragraph(f'<b>{cell}</b>', styles['CustomBodyText']))
            else:
                formatted_row.append(Paragraph(cell, styles['CustomBodyText']))
        formatted_data.append(formatted_row)
    
    # Create table
    table = Table(formatted_data, hAlign='LEFT')
    
    # Style table
    table_style = TableStyle([
        # Header
        ('BACKGROUND', (0, 0), (-1, 0), HexColor("#2563eb")),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 9),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
        ('TOPPADDING', (0, 0), (-1, 0), 10),
        
        # Data cells
        ('BACKGROUND', (0, 1), (-1, -1), colors.white),
        ('TEXTCOLOR', (0, 1), (-1, -1), colors.black),
        ('ALIGN', (0, 1), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 8),
        ('TOPPADDING', (0, 1), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 1), (-1, -1), 6),
        
        # Alternating rows
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, HexColor("#f9fafb")]),
        
        # Grid
        ('GRID', (0, 0), (-1, -1), 0.5, HexColor("#d1d5db")),
        ('BOX', (0, 0), (-1, -1), 1.5, HexColor("#2563eb")),
    ])
    
    table.setStyle(table_style)
    return table


def escape_html(text):
    """Escape HTML special characters"""
    if not isinstance(text, str):
        text = str(text)
    text = text.replace('&', '&amp;')
    text = text.replace('<', '&lt;')
    text = text.replace('>', '&gt;')
    text = text.replace('"', '&quot;')
    text = text.replace("'", '&apos;')
    return text


def create_title_page(styles):
    """Create a professional title page"""
    elements = []
    
    # Add spacing from top
    elements.append(Spacer(1, 2*inch))
    
    # Main title
    elements.append(Paragraph('EduGrid', styles['TitleMain']))
    elements.append(Paragraph('Smart Classroom &amp; Timetable Scheduler', styles['TitleSub']))
    
    elements.append(Spacer(1, 0.5*inch))
    
    # Project info
    elements.append(Paragraph('<b>Smart India Hackathon 2025</b>', styles['TitleInfo']))
    elements.append(Paragraph('Problem Statement ID: SIH25028', styles['TitleInfo']))
    elements.append(Paragraph('Theme: Smart Education', styles['TitleInfo']))
    elements.append(Paragraph('Organization: Government of Jharkhand', styles['TitleInfo']))
    
    elements.append(Spacer(1, 0.5*inch))
    
    # Team info
    elements.append(Paragraph('<b>Team BrainBox</b>', styles['TitleInfo']))
    
    elements.append(Spacer(1, 1*inch))
    
    # Date
    date_str = datetime.now().strftime("%B %d, %Y")
    elements.append(Paragraph(f'<i>{date_str}</i>', styles['TitleInfo']))
    
    # Add page break
    elements.append(PageBreak())
    
    return elements


def generate_pdf_report(md_file_path, output_pdf_path):
    """Main function to generate PDF report"""
    
    print("🔄 Starting PDF generation...")
    
    # Create PDF document
    doc = SimpleDocTemplate(
        output_pdf_path,
        pagesize=A4,
        rightMargin=1*cm,
        leftMargin=1*cm,
        topMargin=2*cm,
        bottomMargin=2*cm,
        title="EduGrid - Project Report",
        author="Team BrainBox",
        subject="Smart India Hackathon 2025 - SIH25028"
    )
    
    # Create styles
    styles = create_styles()
    
    # Build content
    story = []
    
    # Add title page
    print("📄 Creating title page...")
    story.extend(create_title_page(styles))
    
    # Parse markdown and add content
    print("📝 Parsing markdown content...")
    story.extend(parse_markdown_to_pdf_elements(md_file_path, styles))
    
    # Build PDF
    print("🎨 Applying styling and formatting...")
    doc.build(story, canvasmaker=NumberedCanvas)
    
    print(f"✅ PDF generated successfully: {output_pdf_path}")
    print(f"📊 File size: {os.path.getsize(output_pdf_path) / 1024:.2f} KB")


if __name__ == "__main__":
    # Paths
    project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    md_file = os.path.join(project_root, "PROJECT_REPORT.md")
    pdf_file = os.path.join(project_root, "PROJECT_REPORT.pdf")
    
    # Check if markdown file exists
    if not os.path.exists(md_file):
        print(f"❌ Error: {md_file} not found!")
        exit(1)
    
    # Generate PDF
    generate_pdf_report(md_file, pdf_file)
    
    print("\n" + "="*60)
    print("🎉 PDF Report Generation Complete!")
    print("="*60)
    print(f"\n📁 Output file: {pdf_file}")
    print("\n✨ The report features:")
    print("   • Professional title page")
    print("   • Proper bold and italic formatting")
    print("   • Formatted tables with alternating rows")
    print("   • Code blocks with syntax highlighting")
    print("   • Page numbers and footers")
    print("   • Clean, modern design")
    print("   • Mermaid diagrams noted (view online for visuals)")
