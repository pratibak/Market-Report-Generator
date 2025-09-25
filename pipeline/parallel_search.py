import os
import requests
from dotenv import load_dotenv
from typing import List
from pipeline.types import UserInput, SearchResult
from urllib.parse import urlparse, urlunparse
import hashlib
import logging
import socket

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(filename)s - %(funcName)s - %(lineno)d - %(thread)d - %(message)s',
    handlers=[
        logging.FileHandler('parallel_search.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

load_dotenv()

logger.info("Parallel search module initialized")


class ParallelSearch:
    """
    A class to handle Parallel AI search operations with network connectivity checks
    and result processing capabilities.
    """
    
    def __init__(self, api_key: str = None):
        """
        Initialize the ParallelSearch instance.
        
        Args:
            api_key (str, optional): Parallel AI API key. If not provided, will try to load from environment.
        """
        self.api_key = api_key or os.getenv("PARALLEL_API_KEY")
        self.base_url = "https://api.parallel.ai/v1beta/search"
        self.logger = logger
        
        if not self.api_key:
            self.logger.warning("Parallel AI API key is not set. Please add PARALLEL_API_KEY to your .env file")
    
    def check_network_connectivity(self, host="api.parallel.ai", port=443):
        """
        Check network connectivity to Parallel AI API server.
        
        Use Case:
            Verify network connectivity before making API calls to prevent connection errors
            and provide better error messages for troubleshooting network issues.
        
        Args:
            host (str): Hostname to check connectivity to. Defaults to "api.parallel.ai"
            port (int): Port number to check. Defaults to 443 (HTTPS)
        
        Returns:
            bool: True if connection successful, False otherwise
        
        Example:
            >>> searcher = ParallelSearch()
            >>> if searcher.check_network_connectivity():
            ...     print("Network connection successful")
            ... else:
            ...     print("Network connection failed")
            Network connection successful
        """
        try:
            socket.create_connection((host, port), timeout=10)
            self.logger.info(f"Network connectivity to {host}:{port} is working")
            return True
        except socket.error as e:
            self.logger.error(f"Network connectivity check failed for {host}:{port}: {e}")
            return False
    
    def search(self, query: str, max_results: int = 5, exclude_domains: list = None):
        """
        Perform a search using Parallel AI Search API and return extracted content.
        
        Use Case:
            Execute AI-powered web searches for market research, extracting relevant content
            from multiple sources while filtering out unwanted domains for focused results.
        
        Args:
            query (str): Search query string to execute
            max_results (int): Maximum number of results to fetch. Defaults to 5
            exclude_domains (list): List of domain names to exclude from search results
        
        Returns:
            list[dict]: List of search results, each containing title, url, and content
        
        Example:
            >>> searcher = ParallelSearch(api_key)
            >>> results = searcher.search("market size analysis", max_results=3, exclude_domains=['spam.com'])
            >>> for result in results:
            ...     print(f"Title: {result['title']}")
            ...     print(f"URL: {result['url']}")
            Title: Market Size Analysis Report 2024
            URL: https://example.com/report
        """
        self.logger.info(f"Performing Parallel AI search for query: {query}")
        self.logger.info(f"Max results: {max_results}, Exclude domains: {exclude_domains}")
        
        # Check if API key is available
        if not self.api_key:
            self.logger.error("Parallel AI API key is not set. Please add PARALLEL_API_KEY to your .env file")
            self.logger.error(f"Query: {query}")
            self.logger.error(f"Exclude domains: {exclude_domains}")
            return []
        
        # Check network connectivity
        if not self.check_network_connectivity():
            self.logger.error("Cannot reach Parallel AI API server. Check your internet connection.")
            self.logger.error(f"Query: {query}")
            self.logger.error(f"Exclude domains: {exclude_domains}")
            return []
        
        headers = {"x-api-key": self.api_key, "Content-Type": "application/json"}
        
        payload = {
            "objective": query,
            "search_queries": [query],
            "processor": "base",
            "max_results": max_results,
            "max_chars_per_result": 1200
        }

        # Add domain exclusions if provided
        if exclude_domains:
            payload["source_policy"] = {"exclude_domains": ",".join(exclude_domains)}
            self.logger.info(f"Added domain exclusions: {exclude_domains}")

        try:
            self.logger.info("Calling Parallel AI API")
            response = requests.post(self.base_url, json=payload, headers=headers, timeout=30)
            response.raise_for_status()
            self.logger.info("Parallel AI API call successful")

            data = response.json()
            
            # Extract structured results
            results = []
            for item in data.get("results", []):
                # Parallel AI uses 'excerpts' instead of 'content'
                excerpts = item.get("excerpts", [])
                content = item.get("content", "")
                
                # If excerpts is a list, join them
                if isinstance(excerpts, list):
                    content = " ".join(excerpts) if excerpts else content
                
                results.append({
                    "title": item.get("title", ""),
                    "url": item.get("url", ""),
                    "content": content
                })

            self.logger.info(f"Retrieved {len(results)} results from Parallel AI")
            return results
            
        except requests.exceptions.RequestException as e:
            if "Failed to resolve" in str(e) or "nodename nor servname provided" in str(e):
                self.logger.error(f"DNS resolution failed for Parallel AI API: {e}")
                self.logger.error("This could be due to:")
                self.logger.error("- Network connectivity issues")
                self.logger.error("- DNS resolution problems") 
                self.logger.error("- Firewall blocking the connection")
                self.logger.error("- Incorrect API endpoint")
            elif "timeout" in str(e).lower():
                self.logger.error(f"Request timeout for Parallel AI API: {e}")
            else:
                self.logger.error(f"Network error calling Parallel AI API: {e}")
            self.logger.error(f"Query: {query}")
            self.logger.error(f"Exclude domains: {exclude_domains}")
            return []
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 401:
                self.logger.error("Parallel AI API authentication failed. Please check your API key.")
            elif e.response.status_code == 429:
                self.logger.error("Parallel AI API rate limit exceeded. Please try again later.")
            else:
                self.logger.error(f"Parallel AI API HTTP error {e.response.status_code}: {e}")
            self.logger.error(f"Query: {query}")
            self.logger.error(f"Exclude domains: {exclude_domains}")
            return []
        except Exception as e:
            self.logger.error(f"Unexpected error calling Parallel AI API: {e}")
            self.logger.error(f"Query: {query}")
            self.logger.error(f"Exclude domains: {exclude_domains}")
            return []
    
    def fetch_results(self, query: str, user_input: UserInput, top_k: int = None) -> List[SearchResult]:
        """
        Fetch search results using Parallel AI and convert to standardized SearchResult format.
        
        Use Case:
            Execute AI-powered web searches through Parallel AI API, filter results by domain preferences,
            deduplicate content, and convert to standardized format for consistent processing
            in the market research pipeline.
        
        Args:
            query (str): Search query string to execute
            user_input (UserInput): User configuration containing domain filters and result count preferences
            top_k (int, optional): Number of results to fetch. Defaults to user_input.search_results_per_query
        
        Returns:
            List[SearchResult]: List of standardized search results with title, URL, content, and metadata
        
        Example:
            >>> searcher = ParallelSearch(api_key)
            >>> user_input = UserInput(search_results_per_query=5, exclude_domains=['spam.com'])
            >>> results = searcher.fetch_results("market analysis", user_input, top_k=3)
            >>> print(f"Retrieved {len(results)} relevant results")
            Retrieved 3 relevant results
        """
        self.logger.info(f"Fetching Parallel AI results for query: {query}")
        
        # Use user_input.search_results_per_query if top_k is not provided
        if top_k is None:
            top_k = user_input.search_results_per_query
        
        self.logger.info(f"Fetching {top_k} results per query")
        
        # Prepare exclude domains
        exclude_domains = None
        if user_input.exclude_domains:
            exclude_domains = user_input.exclude_domains
            self.logger.info(f"Excluding domains: {exclude_domains}")
        
        # Call Parallel AI search
        raw_results = self.search(
            query=query,
            max_results=top_k,
            exclude_domains=exclude_domains
        )
        
        # Check if we got any results
        if not raw_results:
            self.logger.warning(f"No results returned from Parallel AI for query: {query}")
            self.logger.warning("This could be due to: missing API key, API errors, or no relevant results found")
            return []
        
        # Convert to SearchResult format
        search_results = []
        seen_urls = set()
        
        def normalize_url(url):
            """Normalize URL to remove query parameters and fragments"""
            parsed = urlparse(url)
            return urlunparse(parsed._replace(query="", fragment=""))
        
        for item in raw_results:
            title = item.get("title", "Untitled")
            url = item.get("url", "")
            content = item.get("content", "")
            
            # Skip items with no content
            if not content or len(content.strip()) < 50:
                self.logger.debug(f"Skipping result with insufficient content: {title}")
                continue
            
            # Normalize URL for deduplication
            norm_url = normalize_url(url) if url else ""
            domain = url.split("/")[2] if url and len(url.split("/")) > 2 else "unknown.com"
            
            # Skip duplicates
            if norm_url and norm_url in seen_urls:
                self.logger.debug(f"Skipping duplicate URL: {norm_url}")
                continue
                
            seen_urls.add(norm_url)
            
            search_result = SearchResult(
                title=title,
                content=content,
                source_domain=domain,
                search_query=query,
                url=url
            )
            search_results.append(search_result)
        
        self.logger.info(f"Retrieved {len(search_results)} unique results for query: {query}")
        return search_results


# Backward compatibility functions for existing code
def check_network_connectivity(host="api.parallel.ai", port=443):
    """Backward compatibility function for check_network_connectivity."""
    searcher = ParallelSearch()
    return searcher.check_network_connectivity(host, port)


def parallel_search(api_key: str, query: str, max_results: int = 5, exclude_domains: list = None):
    """Backward compatibility function for parallel_search."""
    searcher = ParallelSearch(api_key)
    return searcher.search(query, max_results, exclude_domains)


def fetch_parallel_results(query: str, user_input: UserInput, top_k: int = None) -> List[SearchResult]:
    """Backward compatibility function for fetch_parallel_results."""
    searcher = ParallelSearch()
    return searcher.fetch_results(query, user_input, top_k)
