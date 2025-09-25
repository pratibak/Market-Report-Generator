import os
import requests
from dotenv import load_dotenv
from typing import List
from pipeline.types import UserInput, SearchResult
from exa_py import Exa
from urllib.parse import urlparse, urlunparse
import hashlib
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(filename)s - %(funcName)s - %(lineno)d - %(thread)d - %(message)s',
    handlers=[
        logging.FileHandler('web_search.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

load_dotenv()

logger.info("Web search module initialized")


class WebSearch:
    """
    A class to handle web search operations using Exa API for market research.
    """
    
    def __init__(self, api_key: str = None):
        """
        Initialize the WebSearch instance.
        
        Args:
            api_key (str, optional): Exa API key. If not provided, will try to load from environment.
        """
        self.api_key = api_key or os.getenv("EXA_API_KEY")
        self.logger = logger
        self.exa_endpoint = "https://api.exa.ai/search"
        
        if not self.api_key:
            self.logger.warning("Exa API key is not set. Please add EXA_API_KEY to your .env file")
    
    def build_exa_filter_query(self, query: str, user_input: UserInput) -> str:
        """
        Build a filtered search query for Exa API with domain and date filters.
        
        Use Case:
            Create optimized search queries that include specific domains, exclude unwanted domains,
            and apply date filtering for more relevant search results.
        
        Args:
            query (str): Base search query string
            user_input (UserInput): User configuration containing domain filters and reference date
        
        Returns:
            str: Complete search query with domain and date filters applied
        
        Example:
            >>> searcher = WebSearch(api_key)
            >>> user_input = UserInput(include_domains=['example.com'], exclude_domains=['spam.com'], reference_date='2024-01-01')
            >>> filtered_query = searcher.build_exa_filter_query('market research', user_input)
            >>> print(filtered_query)
            'market research site:example.com -site:spam.com after:2024-01-01'
        """
        self.logger.info(f"Building Exa filter query for: {query}")
        include = " ".join([f'site:{domain}' for domain in user_input.include_domains])
        exclude = " ".join([f'-site:{domain}' for domain in user_input.exclude_domains])
        date_filter = f'after:{user_input.reference_date}'

        full_query = f"{query} {include} {exclude} {date_filter}".strip()
        self.logger.info(f"Built filter query: {full_query}")
        return full_query

    def fetch_exa_results(self, query: str, user_input: UserInput, top_k: int = None) -> List[SearchResult]:
        """
        Fetch search results from Exa API with domain filtering and content extraction.
        
        Use Case:
            Retrieve web search results for market research, filtering by specific domains,
            excluding unwanted sources, and extracting relevant content for analysis.
        
        Args:
            query (str): Search query string
            user_input (UserInput): User configuration with domain filters, date preferences, and result count
            top_k (int, optional): Number of results to fetch. Defaults to user_input.search_results_per_query
        
        Returns:
            List[SearchResult]: List of search results with title, URL, content, and metadata
        
        Example:
            >>> searcher = WebSearch(api_key)
            >>> user_input = UserInput(search_results_per_query=10, exclude_domains=['spam.com'])
            >>> results = searcher.fetch_exa_results('market size analysis', user_input, top_k=5)
            >>> print(f"Found {len(results)} relevant results")
            Found 5 relevant results
        """
        self.logger.info(f"Fetching Exa results for query: {query}")
        
        # Use user_input.search_results_per_query if top_k is not provided
        if top_k is None:
            top_k = user_input.search_results_per_query
        
        self.logger.info(f"Fetching {top_k} results per query")
        
        exa = Exa(api_key=self.api_key)

        # Prepare parameters
        include_domains = user_input.include_domains if user_input.include_domains else None
        exclude_domains = user_input.exclude_domains if user_input.exclude_domains else None
        
        # Validate domains - ensure they are clean domain names
        def validate_domain(domain):
            """Validate that domain is a clean domain name"""
            if not domain or '.' not in domain:
                return False
            # Should not contain protocol, paths, or ports
            if any(char in domain for char in ['://', '/', ':']):
                return False
            return True
        
        if exclude_domains:
            exclude_domains = [d for d in exclude_domains if validate_domain(d)]
            if not exclude_domains:  # If all were invalid, set to None
                exclude_domains = None
        
        if include_domains:
            include_domains = [d for d in include_domains if validate_domain(d)]
            if not include_domains:  # If all were invalid, set to None
                include_domains = None
        
        # Debug: Print domains being passed to Exa
        if exclude_domains:
            self.logger.info(f"Excluding domains: {exclude_domains}")
        if include_domains:
            self.logger.info(f"Including domains: {include_domains}")
        
        # Compose the search query with domain filters
        search_query = query
        
        # Add include domain filters to the query string (for include_domains, we still use site: syntax)
        if include_domains:
            include_filter = " ".join([f'site:{domain}' for domain in include_domains])
            search_query = f"{search_query} {include_filter}"
        
        # Note: exclude_domains are now passed directly to the API, not added to query string
        # This is more reliable than using -site: syntax in the query
        
        # Add date filter
        # date_filter = f'after:{user_input.reference_date}'
        # search_query = f"{search_query} {date_filter}"
        
        self.logger.info(f"Final search query: {search_query}")

        # Call Exa's search_and_contents
        try:
            self.logger.info(f"Calling Exa API with {top_k} results requested")
            result = exa.search_and_contents(
                search_query,
                text=True,
                num_results=top_k,
                include_domains=include_domains,
                exclude_domains=exclude_domains,
                context = {
                    "max_characters": 4000
                }
            )
            self.logger.info("Exa API call successful")
        except Exception as e:
            self.logger.error(f"Error calling Exa API: {e}")
            self.logger.error(f"Query: {search_query}")
            self.logger.error(f"Include domains: {include_domains}")
            self.logger.error(f"Exclude domains: {exclude_domains}")
            # Return empty results instead of crashing
            return []

        results = getattr(result, "results", [])
        search_results = []

        def normalize_url(url):
            parsed = urlparse(url)
            return urlunparse(parsed._replace(query="", fragment=""))
        seen_urls = set()
        for item in results:
            content = getattr(item, "text", "")
            title = getattr(item, "title", "Untitled")
            url = getattr(item, "url", "")
            # Try multiple possible date fields from Exa
            published_date = None
            for attr in ["published_date", "publishedDate", "date", "publishedAt", "indexedAt"]:
                value = getattr(item, attr, None)
                if value:
                    published_date = str(value)
                    break
            norm_url = normalize_url(url) if url else ""
            domain = url.split("/")[2] if url else "unknown.com"
            if norm_url and norm_url in seen_urls:
                continue  # Skip duplicate normalized URLs
            seen_urls.add(norm_url)
            search_results.append(SearchResult(title=title, content=content, source_domain=domain, search_query=query, url=url, published_date=published_date))
        
        self.logger.info(f"Retrieved {len(search_results)} unique results for query: {query}")
        # print(f"[fetch_exa_results] Query: {query} | Unique Normalized URLs: {len(seen_urls)}")

        return search_results


# Backward compatibility functions for existing code
def build_exa_filter_query(query: str, user_input: UserInput) -> str:
    """Backward compatibility function for build_exa_filter_query."""
    searcher = WebSearch()
    return searcher.build_exa_filter_query(query, user_input)


def fetch_exa_results(query: str, user_input: UserInput, top_k: int = None) -> List[SearchResult]:
    """Backward compatibility function for fetch_exa_results."""
    searcher = WebSearch()
    return searcher.fetch_exa_results(query, user_input, top_k)
