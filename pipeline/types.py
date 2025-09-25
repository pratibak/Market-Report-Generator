from pydantic import BaseModel, Field
from typing import List, Optional


# Input from Streamlit form
class UserInput(BaseModel):
    research_query: str
    style_guidelines: Optional[str] = ""
    include_domains: List[str] = []
    exclude_domains: List[str] = []
    reference_date: str  # YYYY-MM-DD
    search_results_per_query: int = 5  # Number of search results per query
    search_provider: str = "exa"  # Search provider: "exa" or "parallel"


# Output of Claude query generator
class SearchQueryList(BaseModel):
    queries: List[str]  # Should contain exactly 5


# Single result from Exa search
class SearchResult(BaseModel):
    title: str
    content: str  # Cleaned HTML/text, no URL
    source_domain: str
    search_query: str  # The query that produced this result
    url: str  # The source URL
    published_date: Optional[str] = None  # ISO date if available


# GPT relevance output
class RelevanceOutput(BaseModel):
    relevant_or_not: bool
    summary: str
    keypoints: List[str]
    published_date: Optional[str] = None


# Combined result of Exa + GPT filtering
class AnalyzedDocument(BaseModel):
    title: str
    summary: Optional[str] = ""
    keypoints: Optional[List[str]] = []
    relevant: bool


# Final input to Gemini
class GeminiSynthesisInput(BaseModel):
    research_query: str
    style_guidelines: Optional[str] = ""
    summaries: List[str]  # Only from relevant docs
    keypoints: List[str]  # Merged key points from all
