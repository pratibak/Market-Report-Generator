import json
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
from io import BytesIO
from datetime import datetime
import re
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(filename)s - %(funcName)s - %(lineno)d - %(thread)d - %(message)s',
    handlers=[
        logging.FileHandler('pdf_generator.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

logger.info("PDF generator module initialized")


class PDFGenerator:
    def __init__(self, page_size='A4'):
        logger.info(f"Initializing PDF generator with page size: {page_size}")
        self.page_size = A4 if page_size == 'A4' else letter
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
    
    def _setup_custom_styles(self):
        """Setup custom paragraph styles for the report."""
        logger.debug("Setting up custom PDF styles")
        # Title style
        self.title_style = ParagraphStyle(
            'CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=18,
            spaceAfter=30,
            alignment=TA_CENTER,
            textColor=colors.darkblue
        )
        
        # Section header style
        self.section_style = ParagraphStyle(
            'CustomSection',
            parent=self.styles['Heading2'],
            fontSize=14,
            spaceAfter=12,
            spaceBefore=20,
            textColor=colors.darkblue
        )
        
        # Normal text style
        self.normal_style = ParagraphStyle(
            'CustomNormal',
            parent=self.styles['Normal'],
            fontSize=11,
            spaceAfter=6,
            alignment=TA_JUSTIFY,
            leading=14
        )
        
        # Code/monospace style for TOC
        self.code_style = ParagraphStyle(
            'CustomCode',
            parent=self.styles['Code'],
            fontSize=10,
            spaceAfter=6,
            fontName='Courier',
            leading=12
        )
        logger.debug("Custom PDF styles setup completed")
    
    def _clean_text(self, text):
        """Clean and format text for PDF."""
        logger.debug("Cleaning text for PDF formatting")
        if not text:
            return ""
        
        # Remove markdown code blocks
        text = re.sub(r'```[\w]*\n', '', text)
        text = re.sub(r'```', '', text)
        
        # Convert markdown headers to plain text
        text = re.sub(r'^#+\s*', '', text, flags=re.MULTILINE)
        
        # Convert markdown bold to plain text
        text = re.sub(r'\*\*(.*?)\*\*', r'\1', text)
        
        # Convert markdown italic to plain text
        text = re.sub(r'\*(.*?)\*', r'\1', text)
        
        # Convert markdown links to plain text
        text = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', text)
        
        # Clean up extra whitespace
        text = re.sub(r'\n\s*\n', '\n\n', text)
        
        logger.debug("Text cleaning completed")
        return text.strip()
    
    def _split_into_paragraphs(self, text):
        """Split text into paragraphs for better formatting."""
        logger.debug("Splitting text into paragraphs")
        if not text:
            return []
        
        # Split by double newlines first
        paragraphs = text.split('\n\n')
        
        # Further split long paragraphs
        final_paragraphs = []
        for para in paragraphs:
            if len(para) > 500:  # If paragraph is too long
                # Split by single newlines
                sub_paras = para.split('\n')
                final_paragraphs.extend(sub_paras)
            else:
                final_paragraphs.append(para)
        
        return [p.strip() for p in final_paragraphs if p.strip()]
    
    def generate_pdf(self, report_data, research_query, filename=None):
        """
        Generate PDF from report data.
        
        Args:
            report_data (dict): The parsed JSON report data
            research_query (str): The original research query
            filename (str): Optional filename for the PDF
        
        Returns:
            bytes: PDF file as bytes
        """
        # Create a buffer to store the PDF
        buffer = BytesIO()
        
        # Create the PDF document
        doc = SimpleDocTemplate(
            buffer,
            pagesize=self.page_size,
            rightMargin=72,
            leftMargin=72,
            topMargin=72,
            bottomMargin=72
        )
        
        # Build the story (content)
        story = []
        
        # Add title page
        story.append(Paragraph("Market Research Report", self.title_style))
        story.append(Spacer(1, 20))
        story.append(Paragraph(f"Research Topic: {research_query}", self.section_style))
        story.append(Spacer(1, 20))
        story.append(Paragraph(f"Generated on: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}", self.normal_style))
        story.append(PageBreak())
        
        # Add Table of Contents if available
        if report_data.get('toc'):
            story.append(Paragraph("Table of Contents", self.section_style))
            toc_text = self._clean_text(report_data['toc'])
            toc_paragraphs = self._split_into_paragraphs(toc_text)
            
            for para in toc_paragraphs:
                story.append(Paragraph(para, self.code_style))
            
            story.append(PageBreak())
        
        # Add Report Description
        if report_data.get('report_description'):
            story.append(Paragraph("Executive Summary & Market Analysis", self.section_style))
            report_text = self._clean_text(report_data['report_description'])
            report_paragraphs = self._split_into_paragraphs(report_text)
            
            for para in report_paragraphs:
                story.append(Paragraph(para, self.normal_style))
            
            story.append(PageBreak())
        
        # Add Blog Post if available
        if report_data.get('blog'):
            story.append(Paragraph("Blog Post", self.section_style))
            blog_text = self._clean_text(report_data['blog'])
            blog_paragraphs = self._split_into_paragraphs(blog_text)
            
            for para in blog_paragraphs:
                story.append(Paragraph(para, self.normal_style))
            
            story.append(PageBreak())
        
        # Add Press Release if available
        if report_data.get('press_release'):
            story.append(Paragraph("Press Release", self.section_style))
            press_text = self._clean_text(report_data['press_release'])
            press_paragraphs = self._split_into_paragraphs(press_text)
            
            for para in press_paragraphs:
                story.append(Paragraph(para, self.normal_style))
        
        # Add Model Usage Summary if available
        if report_data.get('model_usage_summary'):
            story.append(PageBreak())
            story.append(Paragraph("Model Usage Summary", self.section_style))
            
            if isinstance(report_data['model_usage_summary'], dict):
                # Create a table for the usage summary
                usage_data = []
                for key, value in report_data['model_usage_summary'].items():
                    usage_data.append([key, str(value)])
                
                if usage_data:
                    usage_table = Table(usage_data, colWidths=[2*inch, 3*inch])
                    usage_table.setStyle(TableStyle([
                        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                        ('FONTSIZE', (0, 0), (-1, 0), 12),
                        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                        ('GRID', (0, 0), (-1, -1), 1, colors.black)
                    ]))
                    story.append(usage_table)
            else:
                story.append(Paragraph(str(report_data['model_usage_summary']), self.normal_style))
        
        # Build the PDF
        doc.build(story)
        
        # Get the PDF bytes
        pdf_bytes = buffer.getvalue()
        buffer.close()
        
        return pdf_bytes
    
    def generate_pdf_from_json(self, json_string, research_query, filename=None):
        """
        Generate PDF from JSON string.
        
        Args:
            json_string (str): JSON string containing report data
            research_query (str): The original research query
            filename (str): Optional filename for the PDF
        
        Returns:
            bytes: PDF file as bytes
        """
        try:
            report_data = json.loads(json_string)
            return self.generate_pdf(report_data, research_query, filename)
        except json.JSONDecodeError:
            # If JSON parsing fails, create a simple PDF with the raw text
            buffer = BytesIO()
            doc = SimpleDocTemplate(
                buffer,
                pagesize=self.page_size,
                rightMargin=72,
                leftMargin=72,
                topMargin=72,
                bottomMargin=72
            )
            
            story = []
            story.append(Paragraph("Market Research Report", self.title_style))
            story.append(Spacer(1, 20))
            story.append(Paragraph(f"Research Topic: {research_query}", self.section_style))
            story.append(PageBreak())
            story.append(Paragraph("Report Content", self.section_style))
            story.append(Paragraph(json_string, self.normal_style))
            
            doc.build(story)
            pdf_bytes = buffer.getvalue()
            buffer.close()
            return pdf_bytes


def create_pdf_download(report_json, research_query):
    """
    Create a PDF download from the report JSON with automatic filename generation.
    
    Use Case:
        Convert market research report data to downloadable PDF format,
        automatically generating descriptive filenames based on research queries
        for easy organization and sharing.
    
    Args:
        report_json (str): JSON string containing the report data
        research_query (str): The original research query for filename generation
    
    Returns:
        tuple: (pdf_bytes, filename) - PDF content as bytes and suggested filename
    
    Example:
        >>> pdf_bytes, filename = create_pdf_download(report_json, "AI Market Analysis 2024")
        >>> print(f"Generated PDF: {filename}")
        Generated PDF: market_research_report_AI_Market_Analysis_2024_20241201_143022.pdf
    """
    generator = PDFGenerator()
    
    # Create a sanitized filename
    sanitized_query = re.sub(r'[^a-zA-Z0-9\s-]', '', research_query)[:50]
    filename = f"market_research_report_{sanitized_query.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    
    pdf_bytes = generator.generate_pdf_from_json(report_json, research_query, filename)
    
    return pdf_bytes, filename 