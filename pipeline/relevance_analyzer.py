import asyncio
import openai
import os
from dotenv import load_dotenv
from typing import List
from pipeline.types import RelevanceOutput, SearchResult
import json
import logging
import time
from pipeline.token_tracker import tracker

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(filename)s - %(funcName)s - %(lineno)d - %(thread)d - %(message)s',
    handlers=[
        logging.FileHandler('relevance_analyzer.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

TPM_LIMIT = 120_000
RPM_LIMIT = 200
MAX_CONCURRENT_REQUESTS = 8  # conservative concurrency limit

from asyncio_throttle import Throttler

load_dotenv()

logger.info("Relevance analyzer module initialized")

GPT_MODEL = "gpt-4.1-mini-2025-04-14"

PROMPT_TEMPLATE = """
User Research Query: "{original_query}"

Augmented Query: "{augmented_query}"

---
Document Title: {title}
Published Date: {published_date}
Document Content: {content}
"""

from openai import AsyncOpenAI


class RelevanceAnalyzer:
    """
    A class to handle AI-powered document relevance analysis for market research using OpenAI's GPT API.
    """
    
    def __init__(self, api_key: str = None):
        """
        Initialize the RelevanceAnalyzer instance.
        
        Args:
            api_key (str, optional): OpenAI API key. If not provided, will try to load from environment.
        """
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.logger = logger
        self.gpt_model = GPT_MODEL
        self.prompt_template = PROMPT_TEMPLATE
        
        if not self.api_key:
            self.logger.warning("OpenAI API key is not set. Please add OPENAI_API_KEY to your .env file")
    
    async def safe_create_completion(self, client, *args, **kwargs):
        """
        Safely create OpenAI API completion with retry logic and rate limit handling.
        
        Use Case:
            Handle OpenAI API calls with automatic retry logic for rate limits and temporary errors,
            ensuring reliable completion generation for document analysis in the research pipeline.
        
        Args:
            client: OpenAI client instance
            *args: Positional arguments for the completion request
            **kwargs: Keyword arguments for the completion request
        
        Returns:
            OpenAI completion response or None if all retries fail
        
        Example:
            >>> analyzer = RelevanceAnalyzer(api_key)
            >>> response = await analyzer.safe_create_completion(client, model="gpt-4", messages=[...])
            >>> if response:
            ...     print("API call successful")
            ... else:
            ...     print("API call failed after retries")
            API call successful
        """
        max_retries = 5
        base_delay = 5
        
        for attempt in range(max_retries):
            try:
                self.logger.debug(f"Attempting OpenAI API call (attempt {attempt + 1})")
                return await client.chat.completions.create(*args, **kwargs)
            except openai.RateLimitError as e:
                # Parse the suggested wait time from the error message, fallback to exponential backoff
                import re
                msg = str(e)
                wait = base_delay * (2 ** attempt)  # Exponential backoff: 2, 4, 8, 16, 32 seconds
                
                # Try to extract suggested wait time from error message
                m = re.search(r'Please try again in ([0-9.]+)s', msg)
                if m:
                    wait = max(float(m.group(1)), wait)  # Use the larger of suggested time or our backoff
                
                self.logger.warning(f"OpenAI rate limit hit (attempt {attempt + 1}/{max_retries}), sleeping for {wait:.1f} seconds...")
                await asyncio.sleep(wait)
                
                if attempt == max_retries - 1:
                    self.logger.error("Max retries reached for OpenAI request, returning None")
                    return None
            except Exception as e:
                self.logger.error(f"OpenAI error: {e}")
                if attempt == max_retries - 1:
                    return None
                await asyncio.sleep(base_delay * (2 ** attempt))

    async def analyze_single_doc(self, original_query: str, augmented_query: str, doc: SearchResult, exclude_domains: List[str] = None) -> RelevanceOutput:
        """
        Analyze a single document for relevance to the research query using AI.
        
        Use Case:
            Evaluate individual search results for relevance to market research queries,
            generating summaries and key points for relevant documents while filtering out
            irrelevant content to improve report quality.
        
        Args:
            original_query (str): Original user research query
            augmented_query (str): Enhanced/expanded query for better analysis
            doc (SearchResult): Document to analyze for relevance
            exclude_domains (List[str], optional): List of domains to exclude from analysis
        
        Returns:
            RelevanceOutput: Object containing relevance flag, summary, and key points
        
        Example:
            >>> analyzer = RelevanceAnalyzer(api_key)
            >>> doc = SearchResult(title="Market Report", content="...", source_domain="example.com")
            >>> result = await analyzer.analyze_single_doc("AI market", "AI market analysis 2024", doc)
            >>> print(f"Relevant: {result.relevant_or_not}")
            Relevant: True
        """
        self.logger.info(f"Analyzing document: {doc.title}")
        
        # Skip analysis if document is from an excluded domain
        if exclude_domains and doc.source_domain.lower() in [d.lower() for d in exclude_domains]:
            self.logger.info(f"🚫 Skipping analysis for excluded domain: {doc.source_domain}")
            return RelevanceOutput(
                relevant_or_not=False,
                summary="",
                keypoints=[]
            )
        
        prompt = self.prompt_template.format(
            original_query=original_query,
            augmented_query=augmented_query,
            title=doc.title,
            published_date=doc.published_date or "Unknown",
            content=doc.content
        )
        # print(prompt)

        client = AsyncOpenAI(api_key=self.api_key)
        response = await self.safe_create_completion(
        client,
        model=self.gpt_model,
        messages=[{"role": "system", "content": """You are a research assistant helping analyze search results for a market report.

Below is a document retrieved from a web search. Based on the user query, decide whether this document is relevant.

If it is relevant, return a 500-600 word summary of the content and about 10 bullet points highlighting key facts or findings.
If it's not relevant, return only the relevance flag as false, and leave the other two fields blank.

{
  "relevant_or_not": true | false,
  "summary": "...",
  "keypoints": ["...", "..."]
}
only return the JSON object, no other text"""},
                      {"role": "user", "content": prompt}],
            temperature=0.2,
            max_tokens=4000,
        )

        # Track tokens for OpenAI GPT
        usage = getattr(response, 'usage', None)
        if usage:
            input_tokens = usage.prompt_tokens if hasattr(usage, 'prompt_tokens') else 0
            output_tokens = usage.completion_tokens if hasattr(usage, 'completion_tokens') else 0
        else:
            input_tokens = 0
            output_tokens = 0
        tracker.add('openai', input_tokens, output_tokens)

        # Initialize json_block to avoid UnboundLocalError
        json_block = ""
        
        try:
            json_block = response.choices[0].message.content.strip()
            self.logger.info(f"Raw LLM output: {json_block}")
            parsed = json.loads(json_block)

            return RelevanceOutput(
                relevant_or_not=parsed["relevant_or_not"],
                summary=parsed["summary"] if parsed["relevant_or_not"] else "",
                keypoints=parsed["keypoints"] if parsed["relevant_or_not"] else [],
                published_date=doc.published_date
            )
        except Exception as e:
            self.logger.error(f"Error parsing LLM output: {e}\nOutput was: {json_block}")
            return RelevanceOutput(
                relevant_or_not=False,
                summary="",
                keypoints=[],
                published_date=doc.published_date
            )

    async def analyze_documents(
        self,
        original_query: str,
        augmented_query: str,
        documents: List[SearchResult],
        exclude_domains: List[str] = None
    ) -> List[RelevanceOutput]:
        """
        Analyze multiple documents concurrently for relevance.
        
        Args:
            original_query (str): Original user research query
            augmented_query (str): Enhanced/expanded query for better analysis
            documents (List[SearchResult]): List of documents to analyze
            exclude_domains (List[str], optional): List of domains to exclude from analysis
        
        Returns:
            List[RelevanceOutput]: List of relevance analysis results
        """
        self.logger.info(f"Starting analysis of {len(documents)} documents")
        tasks = [
            self.analyze_single_doc(original_query, augmented_query, doc, exclude_domains)
            for doc in documents
        ]
        results = await asyncio.gather(*tasks)
        self.logger.info(f"Completed analysis of {len(documents)} documents")
        return results

    async def analyze_documents_in_batches(
        self,
        original_query: str,
        augmented_query: str,
        documents: List[SearchResult],
        exclude_domains: List[str] = None
    ) -> List[RelevanceOutput]:
        """
        Analyze multiple documents in batches with rate limiting and concurrency control.
        
        Args:
            original_query (str): Original user research query
            augmented_query (str): Enhanced/expanded query for better analysis
            documents (List[SearchResult]): List of documents to analyze
            exclude_domains (List[str], optional): List of domains to exclude from analysis
        
        Returns:
            List[RelevanceOutput]: List of relevance analysis results
        """
        self.logger.info(f"Starting batch analysis of {len(documents)} documents")
        throttler = Throttler(rate_limit=RPM_LIMIT, period=60.0)
        semaphore = asyncio.Semaphore(MAX_CONCURRENT_REQUESTS)
        results = []

        async def throttled_analyze(doc):
            async with throttler:
                async with semaphore:
                    return await self.analyze_single_doc(original_query, augmented_query, doc, exclude_domains)

        tasks = [throttled_analyze(doc) for doc in documents]
        for coro in asyncio.as_completed(tasks):
            result = await coro
            results.append(result)
        
        self.logger.info(f"Completed batch analysis of {len(documents)} documents")
        return results


# Backward compatibility functions for existing code
async def safe_create_completion(client, *args, **kwargs):
    """Backward compatibility function for safe_create_completion."""
    analyzer = RelevanceAnalyzer()
    return await analyzer.safe_create_completion(client, *args, **kwargs)


async def analyze_single_doc(original_query: str, augmented_query: str, doc: SearchResult, exclude_domains: List[str] = None) -> RelevanceOutput:
    """Backward compatibility function for analyze_single_doc."""
    analyzer = RelevanceAnalyzer()
    return await analyzer.analyze_single_doc(original_query, augmented_query, doc, exclude_domains)


async def analyze_documents(
    original_query: str,
    augmented_query: str,
    documents: List[SearchResult],
    exclude_domains: List[str] = None
) -> List[RelevanceOutput]:
    """Backward compatibility function for analyze_documents."""
    analyzer = RelevanceAnalyzer()
    return await analyzer.analyze_documents(original_query, augmented_query, documents, exclude_domains)


async def analyze_documents_in_batches(
    original_query: str,
    augmented_query: str,
    documents: List[SearchResult],
    exclude_domains: List[str] = None
) -> List[RelevanceOutput]:
    """Backward compatibility function for analyze_documents_in_batches."""
    analyzer = RelevanceAnalyzer()
    return await analyzer.analyze_documents_in_batches(original_query, augmented_query, documents, exclude_domains)
