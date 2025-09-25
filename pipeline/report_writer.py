import os
from dotenv import load_dotenv
from typing import List
from pipeline.types import RelevanceOutput
import google.generativeai as genai
import json
import concurrent.futures
from pipeline.token_tracker import tracker
from google.generativeai.types import HarmCategory, HarmBlockThreshold
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(filename)s - %(funcName)s - %(lineno)d - %(thread)d - %(message)s',
    handlers=[
        logging.FileHandler('report_writer.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

load_dotenv()

logger.info("Report writer module initialized")


class ReportWriter:
    """
    A class to handle AI-powered report generation for market research using Google's Gemini API.
    """
    
    def __init__(self, api_key: str = None):
        """
        Initialize the ReportWriter instance.
        
        Args:
            api_key (str, optional): Gemini API key. If not provided, will try to load from environment.
        """
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        self.logger = logger
        
        if not self.api_key:
            self.logger.warning("Gemini API key is not set. Please add GEMINI_API_KEY to your .env file")
        
        # Configure Gemini
        genai.configure(api_key=self.api_key)
        self.gemini_model = genai.GenerativeModel("gemini-2.5-pro")
        
        # Build safety settings; include CIVIC_INTEGRITY only if available in this SDK version
        self.safety_settings = [
            {"category": HarmCategory.HARM_CATEGORY_HARASSMENT, "threshold": HarmBlockThreshold.BLOCK_ONLY_HIGH},
            {"category": HarmCategory.HARM_CATEGORY_HATE_SPEECH, "threshold": HarmBlockThreshold.BLOCK_ONLY_HIGH},
            {"category": HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT, "threshold": HarmBlockThreshold.BLOCK_ONLY_HIGH},
            {"category": HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT, "threshold": HarmBlockThreshold.BLOCK_ONLY_HIGH},
        ]

        civic_attr = getattr(HarmCategory, "HARM_CATEGORY_CIVIC_INTEGRITY", None)
        if civic_attr is not None:
            self.safety_settings.append({"category": civic_attr, "threshold": HarmBlockThreshold.BLOCK_ONLY_HIGH})
    
    def _build_content_sections(self, summaries: List[RelevanceOutput]) -> str:
        """
        Efficiently build content sections from analyzed document summaries.
        
        Use Case:
            Transform analyzed document summaries into structured content sections
            for report generation, extracting key points and summaries from relevant documents.
        
        Args:
            summaries (List[RelevanceOutput]): List of analyzed document summaries with relevance flags
        
        Returns:
            str: Formatted content sections ready for report generation
        
        Example:
            >>> writer = ReportWriter(api_key)
            >>> summaries = [RelevanceOutput(relevant_or_not=True, summary="Market analysis...", keypoints=["Point 1", "Point 2"])]
            >>> content = writer._build_content_sections(summaries)
            >>> print(content[:50])
            Summary:
            Market analysis...
        """
        self.logger.debug(f"Building content sections from {len(summaries)} summaries")
        if not summaries:
            return ""
        
        sections = []
        for s in summaries:
            if s.relevant_or_not:
                keypoints_str = "\n- ".join(s.keypoints)
                date_line = f"Published Date: {s.published_date}\n" if getattr(s, 'published_date', None) else ""
                sections.append(f"{date_line}Summary:\n{s.summary}\n\nKeypoints:\n- {keypoints_str}")
        
        self.logger.debug(f"Built {len(sections)} content sections")
        return "\n".join(sections)

    def _build_prompt_sections(self, checklist: dict, toc_guidelines: str, style_guidelines: str, 
                              blog_style_guidelines: str, press_release_style_guidelines: str) -> tuple:
        """
        Build prompt sections and output keys for AI report generation.
        
        Use Case:
            Dynamically construct AI prompts based on user preferences for different content types,
            enabling flexible report generation with optional sections like TOC, blog, or press release.
        
        Args:
            checklist (dict): User preferences for enabled content types
            toc_guidelines (str): Guidelines for table of contents generation
            style_guidelines (str): Guidelines for main report style
            blog_style_guidelines (str): Guidelines for blog post style
            press_release_style_guidelines (str): Guidelines for press release style
        
        Returns:
            tuple: (prompt_sections, output_keys, report_enabled, toc_enabled, blog_enabled, press_release_enabled)
        
        Example:
            >>> writer = ReportWriter(api_key)
            >>> checklist = {"report": True, "toc": True, "blog": False}
            >>> sections, keys, *enabled = writer._build_prompt_sections(checklist, toc_guide, style_guide, "", "")
            >>> print(f"Report enabled: {enabled[0]}")
            Report enabled: True
        """
        self.logger.debug("Building prompt sections")
        prompt_sections = []
        output_keys = []
        
        # Pre-compute checklist values to avoid repeated .get() calls
        report_enabled = checklist is None or checklist.get("report", False)
        toc_enabled = checklist is not None and checklist.get("toc", False)
        blog_enabled = checklist is not None and checklist.get("blog", False)
        press_release_enabled = checklist is not None and checklist.get("press_release", False)
        
        if toc_enabled:
            prompt_sections.append(f"Table of Contents:\n{toc_guidelines}")
            output_keys.append('"toc": <containing a table of contents>')
        
        if report_enabled:
            prompt_sections.append(f"Report Description Style Guidelines:\n{style_guidelines}")
            output_keys.append('"report_description": <containing a well-structured market research report description between 3000 and 5000 words in the above report description style>')
        
        if blog_enabled:
            prompt_sections.append(f"Blog Style Guidelines:\n{blog_style_guidelines}")
            output_keys.append('"blog": <containing a blog post in the above blog style>')
        
        if press_release_enabled:
            prompt_sections.append(f"Press Release Style Guidelines:\n{press_release_style_guidelines}")
            output_keys.append('"press_release": <containing a press release in the above press release style>')
        
        self.logger.debug(f"Built prompt sections: TOC={toc_enabled}, Report={report_enabled}, Blog={blog_enabled}, Press={press_release_enabled}")
        return prompt_sections, output_keys, report_enabled, toc_enabled, blog_enabled, press_release_enabled

    def _build_system_instruction(self, prompt_sections: list, output_keys: list, 
                                 report_enabled: bool, toc_enabled: bool, blog_enabled: bool, press_release_enabled: bool) -> str:
        """
        Build comprehensive system instruction for AI report generation.
        
        Use Case:
            Create detailed system prompts that guide AI models to generate professional market research
            content following specific style guidelines and quality standards for executive-level reports.
        
        Args:
            prompt_sections (list): List of content-specific guidelines and requirements
            output_keys (list): List of expected output format keys
            report_enabled (bool): Whether main report generation is enabled
            toc_enabled (bool): Whether table of contents generation is enabled
            blog_enabled (bool): Whether blog post generation is enabled
            press_release_enabled (bool): Whether press release generation is enabled
        
        Returns:
            str: Complete system instruction for AI model
        
        Example:
            >>> writer = ReportWriter(api_key)
            >>> sections = ["Report Guidelines: Professional tone..."]
            >>> keys = ['"report": <content>']
            >>> instruction = writer._build_system_instruction(sections, keys, True, False, False, False)
            >>> print("Instruction length:", len(instruction))
            Instruction length: 1234
        """
        self.logger.debug("Building system instruction")
        task_parts = []
        if toc_enabled:
            task_parts.append("table of contents")
        if report_enabled:
            task_parts.append("comprehensive market report description")
        if blog_enabled:
            task_parts.append("a blog post")
        if press_release_enabled:
            task_parts.append("a press release")
        
        task_description = ", ".join(task_parts)
        
        return f"""You are a senior market research analyst at Expert Market Resarch (EMR), a top-tier consulting firm with expertise in creating executive-level market intelligence reports.

ASSIGNMENT: Create {task_description} based on curated market intelligence from multiple authoritative sources.

CONTENT INTEGRATION PRINCIPLES:
- Synthesize information across sources to identify patterns and insights
- Keep the voice human-like — avoid robotic phrasing, heavy jargon, or unnecessary repetition. Vary sentence length and rhythm to keep the flow natural.
- Prioritize quantitative data and recent market developments
- Maintain analytical objectivity while highlighting strategic implications
- Structure information hierarchically from macro to micro insights
- Resolve conflicts between sources by noting discrepancies

QUALITY STANDARDS:
- Human level sentence phrasing
- Stick to the style guidelines of each section completely
- Executive-level professionalism and clarity
- Data-driven conclusions with supporting evidence
- Forward-looking strategic perspective
- Actionable insights for business decision-makers
- Comprehensive coverage without redundancy

GENERAL GUIDELINES (All Content Types):
- Use UK English
- Avoid unnecessary capitalisation in phrases (e.g., 'Feed manufacturers', 'Digitalization')
- Use proper sentence formatting for new line, spaces and bulletins
- Avoid brackets in descriptions — use full sentences (e.g., 'Founded: 2015' → 'founded in 2015')

{chr(10).join(prompt_sections)}

Only return JSON in the format with keys as specified, no additional sub keys OR TEXT:
{{
  {', '.join(output_keys)}
}}"""

    def _clean_json_response(self, response_text: str) -> str:
        """
        Clean and format JSON response text for parsing.
        
        Use Case:
            Remove code block markers and formatting from AI model responses
            to ensure clean JSON parsing for report generation pipeline.
        
        Args:
            response_text (str): Raw response text from AI model
        
        Returns:
            str: Cleaned text ready for JSON parsing
        
        Example:
            >>> writer = ReportWriter(api_key)
            >>> raw_response = "```json\n{\"key\": \"value\"}\n```"
            >>> cleaned = writer._clean_json_response(raw_response)
            >>> print(cleaned)
            {"key": "value"}
        """
        text = response_text.strip()
        
        # Remove code block markers if present
        if text.startswith('```json'):
            text = text[7:].strip()
        elif text.startswith('```'):
            text = text[3:].strip()
        
        if text.endswith('```'):
            text = text[:-3].strip()
        
        return text

    def _create_filtered_result(self, parsed: dict, report_enabled: bool, toc_enabled: bool, blog_enabled: bool, 
                              press_release_enabled: bool, about_us: str) -> dict:
        """
        Create filtered result dictionary based on enabled content types.
        
        Use Case:
            Filter AI-generated content to include only requested sections,
            ensuring the final output matches user preferences and requirements.
        
        Args:
            parsed (dict): Parsed JSON response from AI model
            report_enabled (bool): Whether main report is enabled
            toc_enabled (bool): Whether table of contents is enabled
            blog_enabled (bool): Whether blog post is enabled
            press_release_enabled (bool): Whether press release is enabled
            about_us (str): About us section content
        
        Returns:
            dict: Filtered result containing only enabled content sections
        
        Example:
            >>> writer = ReportWriter(api_key)
            >>> parsed = {"toc": "Contents...", "report_description": "Report...", "blog": "Blog..."}
            >>> result = writer._create_filtered_result(parsed, True, True, False, False, "About us...")
            >>> print("Keys:", list(result.keys()))
            Keys: ['toc', 'report_description', 'about_us']
        """
        filtered = {}
        
        if toc_enabled:
            filtered["toc"] = parsed.get("toc")
        
        if report_enabled:
            filtered["report_description"] = parsed.get("report_description")
        
        if blog_enabled:
            filtered["blog"] = parsed.get("blog")
        
        if press_release_enabled:
            press_release = parsed.get("press_release")
            if about_us.strip() and press_release:
                press_release = f"{press_release.rstrip()}\n\nAbout Us:\n{about_us.strip()}"
            filtered["press_release"] = press_release
        
        filtered["model_usage_summary"] = tracker.get_summary()
        return filtered

    def _create_error_result(self, report_enabled: bool, toc_enabled: bool, blog_enabled: bool, press_release_enabled: bool) -> dict:
        """Create error result efficiently."""
        filtered = {}
        
        if toc_enabled:
            filtered["toc"] = "No TOC generated."
        
        if report_enabled:
            filtered["report_description"] = "An error occurred while generating the report."
        
        if blog_enabled:
            filtered["blog"] = "An error occurred while generating the blog."
        
        if press_release_enabled:
            filtered["press_release"] = "An error occurred while generating the press release."
        
        filtered["model_usage_summary"] = tracker.get_summary()
        return filtered

    def generate_final_report(
        self,
        summaries: List[RelevanceOutput],
        toc_guidelines: str = "",
        style_guidelines: str = "",
        blog_style_guidelines: str = "",
        press_release_style_guidelines: str = "",
        about_us: str = "",
        checklist: dict = None
    ) -> str:
        """
        Generate a comprehensive market research report using AI.
        
        Args:
            summaries (List[RelevanceOutput]): List of analyzed document summaries
            toc_guidelines (str): Guidelines for table of contents generation
            style_guidelines (str): Guidelines for main report style
            blog_style_guidelines (str): Guidelines for blog post style
            press_release_style_guidelines (str): Guidelines for press release style
            about_us (str): About us section content
            checklist (dict): User preferences for enabled content types
        
        Returns:
            str: JSON string containing the generated report content
        """
        # Early return for empty summaries
        if not summaries:
            result = {}
            if checklist is None or checklist.get("toc", False):
                result["toc"] = "No TOC generated."
            if checklist is None or checklist.get("report", False):
                result["report_description"] = "No relevant documents found to generate report."
            if checklist is not None and checklist.get("blog", False):
                result["blog"] = "No relevant documents found to generate blog."
            if checklist is not None and checklist.get("press_release", False):
                result["press_release"] = "No relevant documents found to generate press release."
            result["model_usage_summary"] = tracker.get_summary()
            return json.dumps(result)

        # Build content efficiently
        combined_content = self._build_content_sections(summaries)
        
        # Build prompt sections and get checklist flags
        prompt_sections, output_keys, report_enabled, toc_enabled, blog_enabled, press_release_enabled = self._build_prompt_sections(
            checklist, toc_guidelines, style_guidelines, blog_style_guidelines, press_release_style_guidelines
        )
        
        # Build system instruction
        system_instruction = self._build_system_instruction(
            prompt_sections, output_keys, report_enabled, toc_enabled, blog_enabled, press_release_enabled
        )
        
        # Create final prompt
        prompt = f"{system_instruction}\n\n---\nContent:\n{combined_content}"

        # Generate content with explicit safety settings
        response = self.gemini_model.generate_content(
            prompt,
            generation_config={"temperature": 0, "max_output_tokens": 40096},
            safety_settings=self.safety_settings,
        )

        # Track tokens efficiently
        usage = getattr(response, 'usage_metadata', None)
        if usage:
            input_tokens = getattr(usage, 'prompt_token_count', 0)
            output_tokens = getattr(usage, 'candidates_token_count', 0)
        else:
            input_tokens = output_tokens = 0
        tracker.add('gemini', input_tokens, output_tokens)

        # Safely extract text (avoid ValueError when content is blocked by SAFETY)
        try:
            response_text = response.text
        except Exception:
            response_text = None

        # If blocked or no text, return graceful error output
        if not response_text:
            filtered = self._create_error_result(report_enabled, toc_enabled, blog_enabled, press_release_enabled)
            filtered["model_usage_summary"] = tracker.get_summary()
            return json.dumps(filtered)

        # Process response
        try:
            json_result = self._clean_json_response(response_text)
            
            # Try to parse as JSON
            try:
                parsed = json.loads(json_result)
                filtered = self._create_filtered_result(
                    parsed, report_enabled, toc_enabled, blog_enabled, press_release_enabled, about_us
                )
                return json.dumps(filtered)
            except json.JSONDecodeError:
                # If not valid JSON, use the text as-is
                filtered = {}
                if toc_enabled:
                    filtered["toc"] = json_result
                if report_enabled:
                    filtered["report_description"] = json_result
                if blog_enabled:
                    filtered["blog"] = json_result
                if press_release_enabled:
                    filtered["press_release"] = json_result
                if about_us.strip() and filtered.get("press_release"):
                    filtered["press_release"] = f"{filtered['press_release'].rstrip()}\n\nAbout Us:\n{about_us.strip()}"
                filtered["model_usage_summary"] = tracker.get_summary()
                return json.dumps(filtered)
                
        except Exception:
            # Return error result
            filtered = self._create_error_result(report_enabled, toc_enabled, blog_enabled, press_release_enabled)
            return json.dumps(filtered)


# Backward compatibility function for existing code
def generate_final_report(
    summaries: List[RelevanceOutput],
    toc_guidelines: str = "",
    style_guidelines: str = "",
    blog_style_guidelines: str = "",
    press_release_style_guidelines: str = "",
    about_us: str = "",
    checklist: dict = None
) -> str:
    """Backward compatibility function for generate_final_report."""
    writer = ReportWriter()
    return writer.generate_final_report(
        summaries, toc_guidelines, style_guidelines, blog_style_guidelines, 
        press_release_style_guidelines, about_us, checklist
    )
