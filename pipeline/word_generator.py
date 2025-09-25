import json
from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml.shared import OxmlElement, qn
from docx.oxml.ns import nsdecls
from docx.oxml import parse_xml
from io import BytesIO
from datetime import datetime
import re
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(filename)s - %(funcName)s - %(lineno)d - %(thread)d - %(message)s',
    handlers=[
        logging.FileHandler('word_generator.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

logger.info("Word generator module initialized")


class WordGenerator:
    def __init__(self):
        logger.info("Initializing Word generator")
        self.doc = None
        self._setup_styles()
    
    def _setup_styles(self):
        """Setup custom paragraph styles for the report."""
        logger.debug("Setting up custom Word styles")
        # This will be called when creating a new document
        pass
    
    def _clean_text(self, text):
        """Clean and format text for Word document."""
        logger.debug("Cleaning text for Word formatting")
        if not text:
            return ""
        
        # Remove markdown code blocks
        text = re.sub(r'```[\w]*\n', '', text)
        text = re.sub(r'```', '', text)
        
        # Convert markdown headers to plain text
        text = re.sub(r'^#+\s*', '', text, flags=re.MULTILINE)
        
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
    
    def _add_heading(self, text, level=1):
        """Add a heading to the document."""
        heading = self.doc.add_heading(text, level)
        if level == 1:
            heading.alignment = WD_ALIGN_PARAGRAPH.CENTER
            # Make title larger and bold
            for run in heading.runs:
                run.font.size = Pt(18)
                run.font.bold = True
        elif level == 2:
            # Make section headers blue and bold
            for run in heading.runs:
                run.font.size = Pt(14)
                run.font.bold = True
        return heading
    
    def _add_paragraph(self, text, style='Normal'):
        """Add a paragraph to the document."""
        if not text.strip():
            return None
        
        # Build paragraph with bold runs for **...** segments
        para = self.doc.add_paragraph()
        # Split on **...** while keeping the delimiters
        parts = re.split(r'(\*\*.*?\*\*)', text)
        for part in parts:
            if not part:
                continue
            if part.startswith('**') and part.endswith('**') and len(part) >= 4:
                run = para.add_run(part[2:-2])
                run.bold = True
            else:
                run = para.add_run(part)
            # Apply base font size
            run.font.size = Pt(11)
        para.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        
        return para
    
    def _add_table(self, data, headers=None):
        """Add a table to the document."""
        if not data:
            return None
        
        # Determine number of columns
        if headers:
            cols = len(headers)
        else:
            cols = len(data[0]) if data else 0
        
        table = self.doc.add_table(rows=1, cols=cols)
        table.style = 'Table Grid'
        
        # Add headers if provided
        if headers:
            hdr_cells = table.rows[0].cells
            for i, header in enumerate(headers):
                hdr_cells[i].text = header
                # Make headers bold
                for paragraph in hdr_cells[i].paragraphs:
                    for run in paragraph.runs:
                        run.font.bold = True
        
        # Add data rows
        start_row = 1 if headers else 0
        for i, row_data in enumerate(data):
            if i >= start_row:
                table.add_row()
            row_cells = table.rows[i + (1 if headers else 0)].cells
            for j, cell_data in enumerate(row_data):
                if j < len(row_cells):
                    row_cells[j].text = str(cell_data)
        
        return table
    
    def generate_word(self, report_data, research_query, filename=None):
        """
        Generate Word document from report data.
        
        Args:
            report_data (dict): The parsed JSON report data
            research_query (str): The original research query
            filename (str): Optional filename for the Word document
        
        Returns:
            bytes: Word document as bytes
        """
        # Create a new document
        self.doc = Document()
        
        # Set up custom styles
        self._setup_document_styles()
        
        # Add title page
        self._add_heading("Market Research Report", 1)
        self.doc.add_paragraph()  # Add space
        self._add_heading(f"Research Topic: {research_query}", 2)
        self.doc.add_paragraph()  # Add space
        self._add_paragraph(f"Generated on: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}")
        self.doc.add_page_break()
        
        # Add Table of Contents if available
        if report_data.get('toc'):
            self._add_heading("Table of Contents", 2)
            toc_text = self._clean_text(report_data['toc'])
            toc_paragraphs = self._split_into_paragraphs(toc_text)
            
            for para in toc_paragraphs:
                # Use monospace font for TOC
                p = self.doc.add_paragraph(para)
                for run in p.runs:
                    run.font.name = 'Courier New'
                    run.font.size = Pt(10)
            
            self.doc.add_page_break()
        
        # Add Report Description
        if report_data.get('report_description'):
            self._add_heading("Report Description", 2)
            report_text = self._clean_text(report_data['report_description'])
            report_paragraphs = self._split_into_paragraphs(report_text)
            
            for para in report_paragraphs:
                self._add_paragraph(para)
            
            self.doc.add_page_break()
        
        # Add Blog Post if available
        if report_data.get('blog'):
            self._add_heading("Blog Post", 2)
            blog_text = self._clean_text(report_data['blog'])
            blog_paragraphs = self._split_into_paragraphs(blog_text)
            
            for para in blog_paragraphs:
                self._add_paragraph(para)
            
            self.doc.add_page_break()
        
        # Add Press Release if available
        if report_data.get('press_release'):
            self._add_heading("Press Release", 2)
            press_text = self._clean_text(report_data['press_release'])
            press_paragraphs = self._split_into_paragraphs(press_text)
            
            for para in press_paragraphs:
                self._add_paragraph(para)
        
        # Add Model Usage Summary if available
        if report_data.get('model_usage_summary'):
            self.doc.add_page_break()
            self._add_heading("Model Usage Summary", 2)
            
            if isinstance(report_data['model_usage_summary'], dict):
                # Create a table for the usage summary
                usage_data = []
                for key, value in report_data['model_usage_summary'].items():
                    usage_data.append([key, str(value)])
                
                if usage_data:
                    self._add_table(usage_data, ["Metric", "Value"])
            else:
                self._add_paragraph(str(report_data['model_usage_summary']))
        
        # Save to BytesIO buffer
        buffer = BytesIO()
        self.doc.save(buffer)
        buffer.seek(0)
        
        return buffer.getvalue()
    
    def _setup_document_styles(self):
        """Setup custom styles for the document."""
        logger.debug("Setting up document styles")
        
        # Get the styles
        styles = self.doc.styles
        
        # Create custom title style
        if 'Custom Title' not in [style.name for style in styles]:
            title_style = styles.add_style('Custom Title', WD_STYLE_TYPE.PARAGRAPH)
            title_font = title_style.font
            title_font.name = 'Arial'
            title_font.size = Pt(18)
            title_font.bold = True
            title_style.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        # Create custom heading style
        if 'Custom Heading' not in [style.name for style in styles]:
            heading_style = styles.add_style('Custom Heading', WD_STYLE_TYPE.PARAGRAPH)
            heading_font = heading_style.font
            heading_font.name = 'Arial'
            heading_font.size = Pt(14)
            heading_font.bold = True
        
        logger.debug("Document styles setup completed")
    
    def generate_word_from_json(self, json_string, research_query, filename=None):
        """
        Generate Word document from JSON string.
        
        Args:
            json_string (str): JSON string containing report data
            research_query (str): The original research query
            filename (str): Optional filename for the Word document
        
        Returns:
            bytes: Word document as bytes
        """
        try:
            report_data = json.loads(json_string)
            return self.generate_word(report_data, research_query, filename)
        except json.JSONDecodeError:
            # If JSON parsing fails, create a simple Word document with the raw text
            self.doc = Document()
            self._setup_document_styles()
            
            self._add_heading("Market Research Report", 1)
            self.doc.add_paragraph()
            self._add_heading(f"Research Topic: {research_query}", 2)
            self.doc.add_page_break()
            self._add_heading("Report Content", 2)
            self._add_paragraph(json_string)
            
            # Save to BytesIO buffer
            buffer = BytesIO()
            self.doc.save(buffer)
            buffer.seek(0)
            
            return buffer.getvalue()


def create_word_download(report_json, research_query):
    """
    Create a Word document download from the report JSON with automatic filename generation.
    
    Use Case:
        Convert market research report data to downloadable Word format,
        automatically generating descriptive filenames based on research queries
        for easy organization and sharing.
    
    Args:
        report_json (str): JSON string containing the report data
        research_query (str): The original research query for filename generation
    
    Returns:
        tuple: (word_bytes, filename) - Word content as bytes and suggested filename
    
    Example:
        >>> word_bytes, filename = create_word_download(report_json, "AI Market Analysis 2024")
        >>> print(f"Generated Word document: {filename}")
        Generated Word document: market_research_report_AI_Market_Analysis_2024_20241201_143022.docx
    """
    generator = WordGenerator()
    
    # Create a sanitized filename
    sanitized_query = re.sub(r'[^a-zA-Z0-9\s-]', '', research_query)[:50]
    filename = f"market_research_report_{sanitized_query.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.docx"
    
    word_bytes = generator.generate_word_from_json(report_json, research_query, filename)
    
    return word_bytes, filename
