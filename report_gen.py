import anthropic
import base64
from datetime import datetime
import os
from dotenv import load_dotenv
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
import re

# Load environment variables from .env file
load_dotenv()

class DDRGenerator:
    def __init__(self):
        # Get API key from environment variable
        api_key = os.getenv('ANTHROPIC_API_KEY')
        if not api_key:
            raise ValueError("ANTHROPIC_API_KEY not found in environment variables. Please check your .env file.")
        self.client = anthropic.Anthropic(api_key=api_key)
        
    def read_pdf_content(self, pdf_path):
        """Read PDF content and convert to base64"""
        if not os.path.exists(pdf_path):
            raise FileNotFoundError(f"PDF file not found: {pdf_path}")
        
        with open(pdf_path, 'rb') as f:
            pdf_data = f.read()
        return base64.b64encode(pdf_data).decode('utf-8')
    
    def markdown_to_pdf_elements(self, markdown_text, styles):
        """Convert markdown text to ReportLab flowable elements"""
        elements = []
        lines = markdown_text.split('\n')
        i = 0
        
        while i < len(lines):
            line = lines[i].strip()
            
            # Skip empty lines
            if not line:
                elements.append(Spacer(1, 0.1 * inch))
                i += 1
                continue
            
            # Handle headers
            if line.startswith('# '):
                text = line[2:].strip()
                elements.append(Paragraph(text, styles['CustomTitle']))
                elements.append(Spacer(1, 0.2 * inch))
            elif line.startswith('## '):
                text = line[3:].strip()
                elements.append(Paragraph(text, styles['CustomHeading1']))
                elements.append(Spacer(1, 0.15 * inch))
            elif line.startswith('### '):
                text = line[4:].strip()
                elements.append(Paragraph(text, styles['CustomHeading2']))
                elements.append(Spacer(1, 0.1 * inch))
            elif line.startswith('#### '):
                text = line[5:].strip()
                elements.append(Paragraph(text, styles['CustomHeading3']))
                elements.append(Spacer(1, 0.1 * inch))
            
            # Handle bullet points
            elif line.startswith('- ') or line.startswith('* '):
                text = line[2:].strip()
                # Clean up bold markdown
                text = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', text)
                text = re.sub(r'\*(.+?)\*', r'<i>\1</i>', text)
                bullet_style = ParagraphStyle(
                    'BulletStyle',
                    parent=styles['CustomNormal'],
                    leftIndent=20,
                    bulletIndent=10,
                    spaceAfter=6
                )
                elements.append(Paragraph(f"• {text}", bullet_style))
            
            # Handle numbered lists
            elif re.match(r'^\d+\.\s', line):
                text = re.sub(r'^\d+\.\s', '', line).strip()
                # Clean up bold markdown
                text = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', text)
                text = re.sub(r'\*(.+?)\*', r'<i>\1</i>', text)
                num_style = ParagraphStyle(
                    'NumberStyle',
                    parent=styles['CustomNormal'],
                    leftIndent=20,
                    spaceAfter=6
                )
                elements.append(Paragraph(text, num_style))
            
            # Handle horizontal rules
            elif line.startswith('---') or line.startswith('==='):
                elements.append(Spacer(1, 0.1 * inch))
                elements.append(Table([['']]*1, colWidths=[6.5*inch], 
                    style=[('LINEABOVE', (0,0), (-1,0), 1, colors.black)]))
                elements.append(Spacer(1, 0.1 * inch))
            
            # Regular paragraph
            else:
                text = line
                # Clean up bold markdown
                text = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', text)
                text = re.sub(r'\*(.+?)\*', r'<i>\1</i>', text)
                
                # Check if it's bold text (likely a subheading)
                if text.startswith('<b>') and text.endswith('</b>'):
                    bold_style = ParagraphStyle(
                        'BoldStyle',
                        parent=styles['CustomNormal'],
                        fontName='Helvetica-Bold',
                        fontSize=11,
                        spaceAfter=8
                    )
                    elements.append(Paragraph(text, bold_style))
                else:
                    elements.append(Paragraph(text, styles['CustomNormal']))
                    elements.append(Spacer(1, 0.05 * inch))
            
            i += 1
        
        return elements
    
    def create_pdf_from_markdown(self, markdown_content, output_path, timestamp):
        """Create a formatted PDF from markdown content"""
        
        # Create the PDF document
        doc = SimpleDocTemplate(
            output_path,
            pagesize=letter,
            rightMargin=0.75*inch,
            leftMargin=0.75*inch,
            topMargin=1*inch,
            bottomMargin=0.75*inch
        )
        
        # Container for the 'Flowable' objects
        elements = []
        
        # Define custom styles
        styles = getSampleStyleSheet()
        
        # Custom title style
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Title'],
            fontSize=20,
            textColor=colors.HexColor('#1a1a1a'),
            spaceAfter=12,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        )
        
        # Custom heading styles
        h1_style = ParagraphStyle(
            'CustomHeading1',
            parent=styles['Heading1'],
            fontSize=16,
            textColor=colors.HexColor('#2c3e50'),
            spaceAfter=12,
            spaceBefore=16,
            fontName='Helvetica-Bold',
            borderPadding=5,
            leftIndent=0
        )
        
        h2_style = ParagraphStyle(
            'CustomHeading2',
            parent=styles['Heading2'],
            fontSize=13,
            textColor=colors.HexColor('#34495e'),
            spaceAfter=10,
            spaceBefore=12,
            fontName='Helvetica-Bold'
        )
        
        h3_style = ParagraphStyle(
            'CustomHeading3',
            parent=styles['Heading3'],
            fontSize=11,
            textColor=colors.HexColor('#445566'),
            spaceAfter=8,
            spaceBefore=10,
            fontName='Helvetica-Bold'
        )
        
        normal_style = ParagraphStyle(
            'CustomNormal',
            parent=styles['Normal'],
            fontSize=10,
            leading=14,
            alignment=TA_JUSTIFY,
            spaceAfter=6
        )
        
        # Add custom styles to the stylesheet
        styles.add(title_style, alias='CustomTitle')
        styles.add(h1_style, alias='CustomHeading1')
        styles.add(h2_style, alias='CustomHeading2')
        styles.add(h3_style, alias='CustomHeading3')
        styles.add(normal_style, alias='CustomNormal')
        
        # Add header
        header = Paragraph("DETAILED DIAGNOSTIC REPORT (DDR)", styles['CustomTitle'])
        elements.append(header)
        elements.append(Spacer(1, 0.1 * inch))
        
        # Add a horizontal line
        elements.append(Table([['']]*1, colWidths=[6.5*inch], 
            style=[('LINEABOVE', (0,0), (-1,0), 2, colors.HexColor('#2c3e50'))]))
        elements.append(Spacer(1, 0.3 * inch))
        
        # Convert markdown content to PDF elements
        content_elements = self.markdown_to_pdf_elements(markdown_content, styles)
        elements.extend(content_elements)
        
        # Build the PDF
        doc.build(elements)
    
    def generate_ddr(self, sample_report_path, thermal_report_path, output_path):
        """Generate DDR PDF from inspection and thermal reports"""
        
        print(f"Reading Inspection Report: {sample_report_path}")
        sample_report_b64 = self.read_pdf_content(sample_report_path)
        
        print(f"Reading Thermal Report: {thermal_report_path}")
        thermal_report_b64 = self.read_pdf_content(thermal_report_path)
        
        # Create the prompt for Claude
        system_prompt = """You are an expert building inspection analyst tasked with generating a professional Detailed Diagnostic Report (DDR) from raw inspection data.

Your goal is to analyze the provided inspection and thermal reports and create a comprehensive, client-ready DDR.

CRITICAL RULES:
1. DO NOT invent facts - only use information present in the documents
2. If information conflicts between documents, explicitly mention the conflict
3. If information is missing, write "Not Available" or "Information not provided in source documents"
4. Use simple, client-friendly language
5. Avoid unnecessary technical jargon unless essential
6. Combine related observations logically
7. Eliminate duplicate points
8. Present findings in a structured, professional manner

OUTPUT STRUCTURE (Must include all sections):
1. Property Issue Summary - Brief overview of key problems identified
2. Area-wise Observations - Detailed findings organized by location/room
3. Probable Root Cause - Analysis of underlying causes for issues
4. Severity Assessment - Classification (Critical/High/Medium/Low) with reasoning
5. Recommended Actions - Specific steps to address issues, prioritized by severity
6. Additional Notes - Any supplementary information, limitations, or context
7. Missing or Unclear Information - Explicitly list what data is not available

FORMATTING GUIDELINES:
- Use clear headings (## for main sections, ### for subsections)
- Bullet points for lists (use - or *)
- Professional tone suitable for client presentation
- Logical flow from observations to recommendations
- Keep paragraphs concise and focused"""

        user_prompt = """Please analyze the following two documents:

1. INSPECTION REPORT - Contains site observations and issue descriptions
2. THERMAL REPORT - Contains temperature readings and thermal imaging findings

Your task:
- Extract all relevant observations from both documents
- Cross-reference findings (e.g., thermal anomalies with visual observations)
- Identify patterns and root causes
- Assess severity based on evidence
- Provide actionable recommendations

Generate a complete DDR following the required structure. Be thorough but concise. If you notice any data quality issues, contradictions, or gaps, explicitly mention them in the appropriate sections.

IMPORTANT: Format your response in clean markdown using ## for main headings and ### for subheadings. Use bullet points (- or *) for lists."""

        print("Processing documents with Claude Sonnet 4...")
        
        # Call Claude API with both documents
        try:
            response = self.client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=16000,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "document",
                                "source": {
                                    "type": "base64",
                                    "media_type": "application/pdf",
                                    "data": sample_report_b64
                                }
                            },
                            {
                                "type": "document",
                                "source": {
                                    "type": "base64",
                                    "media_type": "application/pdf",
                                    "data": thermal_report_b64
                                }
                            },
                            {
                                "type": "text",
                                "text": user_prompt
                            }
                        ]
                    }
                ],
                system=system_prompt
            )
            
            # Extract the generated DDR
            ddr_content = ""
            for block in response.content:
                if block.type == "text":
                    ddr_content += block.text
            
            # Create output directory if it doesn't exist
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            
            # Generate timestamp
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            # Create PDF from markdown content
            print(" Generating PDF document...")
            self.create_pdf_from_markdown(ddr_content, output_path, timestamp)
            
            print(f" DDR successfully generated and saved to: {output_path}")
            return ddr_content
            
        except Exception as e:
            print(f" Error generating DDR: {str(e)}")
            raise

def main():
    print(" Starting DDR Generation Process...")
    print("="*80 + "\n")
    
    try:
        generator = DDRGenerator()
    except ValueError as e:
        print(f" {e}")
        return
    
    base_path = r"C:\Users\Khushi Mishra\Downloads\AI_DocSystem"
    
    sample_report = os.path.join(base_path, "Sample Report.pdf")
    thermal_report = os.path.join(base_path, "Thermal Images.pdf")
    output_pdf = os.path.join(base_path, "outputs", "Generated_DDR_Report.pdf")
    
    if not os.path.exists(sample_report):
        print(f" Sample Report not found at: {sample_report}")
        print("Please ensure Sample Report.pdf is in the AI_DocSystem folder.")
        return
    
    if not os.path.exists(thermal_report):
        print(f" Thermal Report not found at: {thermal_report}")
        print("Please ensure Thermal Images.pdf is in the AI_DocSystem folder.")
        return
    
    # Generate the DDR
    try:
        ddr_content = generator.generate_ddr(
            sample_report_path=sample_report,
            thermal_report_path=thermal_report,
            output_path=output_pdf
        )
        
        print("\n" + "="*80)
        print(" DDR GENERATION COMPLETE")
        print("="*80)
        print(f"\n PDF report saved to: {output_pdf}")
        print(f"\n You can now open the PDF file to view the complete report.")
            
    except Exception as e:
        print(f"\n Failed to generate DDR: {str(e)}")

if __name__ == "__main__":
    main()