import anthropic
from pipeline.types import UserInput, SearchQueryList
import os
from dotenv import load_dotenv
import datetime
import time
from pipeline.token_tracker import tracker
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(filename)s - %(funcName)s - %(lineno)d - %(thread)d - %(message)s',
    handlers=[
        logging.FileHandler('query_generator.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

load_dotenv()

logger.info("Query generator module initialized")


class QueryGenerator:
    """
    A class to handle AI-powered search query generation for market research using Anthropic's Claude API.
    """
    
    def __init__(self, api_key: str = None):
        """
        Initialize the QueryGenerator instance.
        
        Args:
            api_key (str, optional): Anthropic API key. If not provided, will try to load from environment.
        """
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
        self.claude_client = anthropic.Anthropic(api_key=self.api_key)
        self.logger = logger
        
        if not self.api_key:
            self.logger.warning("Anthropic API key is not set. Please add ANTHROPIC_API_KEY to your .env file")
        
        self.prompt_template = """
Research Topic: {research_query}
"""
        
        self.system_prompt = """You are an expert market research analyst with 15+ years of experience in competitive intelligence and market sizing.

OBJECTIVE: Generate exactly 5 strategic web search queries that will comprehensively cover the research topic from multiple analytical angles.

QUERY REQUIREMENTS:
1. Each query must be 3-8 words long
2. Use specific, searchable terminology 
3. Include relevant year/timeframe when appropriate
4. Focus on factual, data-driven sources
5. Ensure queries complement each other without overlap

Generate queries in different sectors:
1. Overview, market size, revenue and CAGR
2. Deep dive into trends, technologies, and drivers
3. Competitors and key players
4. Future outlook and forecast
5. Other relevant query

OUTPUT FORMAT:
Return ONLY a Python list of 5 strings, no additional text or explanations.
Example: ["market size forecast 2024", "key players competitive analysis", "emerging trends technology"]"""
    
    def generate_search_queries(self, user_input: UserInput) -> SearchQueryList:
        """
        Generate strategic search queries for market research using AI-powered analysis.
        
        Use Case:
            Create optimized search queries that comprehensively cover a research topic
            from multiple analytical angles including market size, trends, competitors,
            and future outlook for comprehensive market research.
        
        Args:
            user_input (UserInput): User configuration containing the research topic and preferences
        
        Returns:
            SearchQueryList: Object containing 5 strategic search queries optimized for web search
        
        Example:
            >>> generator = QueryGenerator(api_key)
            >>> user_input = UserInput(research_query="AI in healthcare market analysis")
            >>> queries = generator.generate_search_queries(user_input)
            >>> print(queries.queries)
            ['AI healthcare market size 2024', 'healthcare AI key players', 'AI healthcare trends technology', 'healthcare AI future forecast', 'AI healthcare competitive analysis']
        """
        self.logger.info(f"Generating search queries for research topic: {user_input.research_query}")
        
        prompt = self.prompt_template.format(research_query=user_input.research_query)

        try:
            self.logger.info("Calling Anthropic API to generate search queries")
            response = self.claude_client.messages.create(
                model="claude-3-5-haiku-20241022",
                max_tokens=1000,
                temperature=0.1,
                system=self.system_prompt,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            self.logger.info("Anthropic API call successful")

            # Track tokens for Anthropic
            usage = getattr(response, 'usage', None)
            if usage:
                input_tokens = usage.input_tokens if hasattr(usage, 'input_tokens') else 0
                output_tokens = usage.output_tokens if hasattr(usage, 'output_tokens') else 0
            else:
                input_tokens = 0
                output_tokens = 0
            tracker.add('anthropic', input_tokens, output_tokens)
            self.logger.info(f"Token usage tracked - Input: {input_tokens}, Output: {output_tokens}")

            content = response.content[0].text

            # Extract queries as a list (handles numbered or bulleted)
            queries = [
                line.strip("-1234. ").strip()
                for line in content.strip().split("\n")
                if line.strip()
            ]
            queries = [q for q in queries if len(q) > 10][:5]
            
            self.logger.info(f"Generated {len(queries)} search queries: {queries}")
            # print(queries) 
            return SearchQueryList(queries=queries)
            
        except Exception as e:
            self.logger.error(f"Error generating search queries: {e}")
            raise


# Backward compatibility function for existing code
def generate_search_queries(user_input: UserInput) -> SearchQueryList:
    """Backward compatibility function for generate_search_queries."""
    generator = QueryGenerator()
    return generator.generate_search_queries(user_input)

