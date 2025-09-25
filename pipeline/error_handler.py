"""
Comprehensive Error Handling Module for Market Research Report Generator

This module provides centralized error handling, logging, and user-friendly error messages
for all components of the application.
"""

import logging
import traceback
import sys
from typing import Dict, Any, Optional, Callable
from functools import wraps
import streamlit as st
from datetime import datetime
import time

# Configure logging
logger = logging.getLogger(__name__)

class ErrorHandler:
    """Centralized error handling for the application."""
    
    def __init__(self):
        self.error_count = 0
        self.error_log = []
        self.recovery_suggestions = {
            'api_key_missing': [
                "Check your .env file for missing API keys",
                "Verify API keys are correctly formatted",
                "Ensure API keys have proper permissions"
            ],
            'network_error': [
                "Check your internet connection",
                "Verify firewall settings",
                "Try using a different network"
            ],
            'rate_limit': [
                "Wait a few minutes before retrying",
                "Check your API usage limits",
                "Consider upgrading your API plan"
            ],
            'invalid_input': [
                "Review your input parameters",
                "Check for special characters",
                "Ensure required fields are filled"
            ],
            'pdf_generation': [
                "Check available disk space",
                "Verify ReportLab installation",
                "Ensure output directory permissions"
            ]
        }
    
    def log_error(self, error: Exception, context: str = "", user_message: str = "") -> Dict[str, Any]:
        """Log an error with context and return error details."""
        self.error_count += 1
        
        error_info = {
            'timestamp': datetime.now().isoformat(),
            'error_type': type(error).__name__,
            'error_message': str(error),
            'context': context,
            'user_message': user_message,
            'traceback': traceback.format_exc(),
            'error_id': f"ERR_{self.error_count:04d}"
        }
        
        self.error_log.append(error_info)
        
        # Log to file
        logger.error(f"Error {error_info['error_id']}: {error_info['error_type']} - {error_info['error_message']}")
        logger.error(f"Context: {context}")
        logger.error(f"Traceback: {error_info['traceback']}")
        
        return error_info
    
    def get_recovery_suggestions(self, error_type: str) -> list:
        """Get recovery suggestions for a specific error type."""
        return self.recovery_suggestions.get(error_type, [
            "Check the application logs for more details",
            "Restart the application",
            "Contact support if the issue persists"
        ])
    
    def display_error(self, error_info: Dict[str, Any], show_traceback: bool = False):
        """Display error information in Streamlit."""
        st.error(f"❌ **Error {error_info['error_id']}**: {error_info['user_message'] or error_info['error_message']}")
        
        if show_traceback and st.checkbox("Show technical details", key=f"show_trace_{error_info['error_id']}"):
            with st.expander("Technical Details"):
                st.code(f"Error Type: {error_info['error_type']}")
                st.code(f"Context: {error_info['context']}")
                st.code(f"Traceback:\n{error_info['traceback']}")
        
        # Show recovery suggestions
        error_category = self._categorize_error(error_info)
        suggestions = self.get_recovery_suggestions(error_category)
        
        if suggestions:
            st.warning("💡 **Recovery Suggestions:**")
            for suggestion in suggestions:
                st.markdown(f"• {suggestion}")
    
    def _categorize_error(self, error_info: Dict[str, Any]) -> str:
        """Categorize error for appropriate recovery suggestions."""
        error_msg = error_info['error_message'].lower()
        error_type = error_info['error_type']
        
        if 'api' in error_msg and ('key' in error_msg or 'authentication' in error_msg):
            return 'api_key_missing'
        elif any(term in error_msg for term in ['connection', 'timeout', 'network', 'dns']):
            return 'network_error'
        elif any(term in error_msg for term in ['rate limit', 'quota', 'too many requests']):
            return 'rate_limit'
        elif any(term in error_msg for term in ['invalid', 'validation', 'format']):
            return 'invalid_input'
        elif 'pdf' in error_msg or 'reportlab' in error_msg:
            return 'pdf_generation'
        else:
            return 'unknown'
    
    def handle_api_error(self, error: Exception, api_name: str, context: str = "") -> Dict[str, Any]:
        """Handle API-specific errors with detailed logging."""
        user_message = f"Error communicating with {api_name} API"
        
        if "authentication" in str(error).lower():
            user_message = f"Authentication failed for {api_name} API. Please check your API key."
        elif "rate limit" in str(error).lower():
            user_message = f"Rate limit exceeded for {api_name} API. Please wait before retrying."
        elif "quota" in str(error).lower():
            user_message = f"API quota exceeded for {api_name}. Please check your usage limits."
        
        return self.log_error(error, context, user_message)
    
    def handle_network_error(self, error: Exception, context: str = "") -> Dict[str, Any]:
        """Handle network-related errors."""
        user_message = "Network connection error. Please check your internet connection."
        return self.log_error(error, context, user_message)
    
    def handle_validation_error(self, error: Exception, field_name: str = "", context: str = "") -> Dict[str, Any]:
        """Handle input validation errors."""
        user_message = f"Invalid input{f' for {field_name}' if field_name else ''}. Please check your parameters."
        return self.log_error(error, context, user_message)
    
    def handle_pdf_error(self, error: Exception, context: str = "") -> Dict[str, Any]:
        """Handle PDF generation errors."""
        user_message = "PDF generation failed. Please check the logs for details."
        return self.log_error(error, context, user_message)
    
    def get_error_summary(self) -> Dict[str, Any]:
        """Get a summary of all errors encountered."""
        return {
            'total_errors': self.error_count,
            'error_types': list(set(err['error_type'] for err in self.error_log)),
            'recent_errors': self.error_log[-5:] if self.error_log else [],
            'timestamp': datetime.now().isoformat()
        }
    
    def clear_errors(self):
        """Clear the error log."""
        self.error_log.clear()
        self.error_count = 0

# Global error handler instance
error_handler = ErrorHandler()

def handle_errors(func: Callable) -> Callable:
    """
    Decorator to handle errors in functions with centralized error handling.
    
    Use Case:
        Wrap functions to automatically catch and log errors, providing consistent
        error handling across the application without cluttering individual functions.
    
    Args:
        func (Callable): Function to wrap with error handling
    
    Returns:
        Callable: Wrapped function with error handling
    
    Example:
        >>> @handle_errors
        ... def risky_function():
        ...     raise ValueError("Something went wrong")
        >>> result = risky_function()
        >>> print(result)
        None
    """
    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except Exception as e:
            error_info = error_handler.log_error(e, f"Function: {func.__name__}")
            error_handler.display_error(error_info)
            return None
    return wrapper

def handle_streamlit_errors(func: Callable) -> Callable:
    """
    Decorator specifically for Streamlit functions with enhanced error handling.
    
    Use Case:
        Wrap Streamlit functions to provide user-friendly error messages, recovery suggestions,
        and proper error logging while maintaining the Streamlit user experience.
    
    Args:
        func (Callable): Streamlit function to wrap with error handling
    
    Returns:
        Callable: Wrapped function with Streamlit-specific error handling
    
    Example:
        >>> @handle_streamlit_errors
        ... def streamlit_function():
        ...     st.write("Processing...")
        ...     raise RuntimeError("Processing failed")
        >>> streamlit_function()
        # Displays error message in Streamlit with recovery suggestions
    """
    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except Exception as e:
            error_info = error_handler.log_error(e, f"Streamlit Function: {func.__name__}")
            
            # Display error in Streamlit
            st.error(f"❌ An error occurred: {error_info['user_message'] or error_info['error_message']}")
            
            # Show recovery suggestions
            error_category = error_handler._categorize_error(error_info)
            suggestions = error_handler.get_recovery_suggestions(error_category)
            
            if suggestions:
                st.warning("💡 **Recovery Suggestions:**")
                for suggestion in suggestions:
                    st.markdown(f"• {suggestion}")
            
            # Log to console
            logger.error(f"Streamlit error in {func.__name__}: {e}")
            logger.error(traceback.format_exc())
            
            return None
    return wrapper

# Specific error handling functions
def handle_api_key_error(api_name: str, api_key: Optional[str]) -> bool:
    """
    Check if API key is missing and handle accordingly with user notification.
    
    Use Case:
        Validate API key availability before making API calls, providing clear
        error messages to users when authentication credentials are missing.
    
    Args:
        api_name (str): Name of the API service (e.g., "OpenAI", "Exa")
        api_key (Optional[str]): API key to validate
    
    Returns:
        bool: True if API key is present, False if missing
    
    Example:
        >>> if handle_api_key_error("OpenAI", os.getenv("OPENAI_API_KEY")):
        ...     print("API key is valid")
        ... else:
        ...     print("API key is missing")
        API key is missing
    """
    if not api_key:
        error_msg = f"{api_name} API key is missing. Please add it to your .env file."
        st.error(f"❌ {error_msg}")
        logger.error(error_msg)
        return False
    return True

def handle_rate_limit_error(api_name: str, retry_after: int = 60):
    """
    Handle rate limit errors with user-friendly message and logging.
    
    Use Case:
        Inform users when API rate limits are exceeded, providing clear guidance
        on when to retry and logging the event for monitoring purposes.
    
    Args:
        api_name (str): Name of the API service that hit the rate limit
        retry_after (int): Number of seconds to wait before retrying. Defaults to 60
    
    Example:
        >>> handle_rate_limit_error("OpenAI", 120)
        # Displays warning message: "Rate limit exceeded for OpenAI API. Please wait 120 seconds before retrying."
    """
    st.warning(f"⚠️ Rate limit exceeded for {api_name} API. Please wait {retry_after} seconds before retrying.")
    logger.warning(f"Rate limit exceeded for {api_name} API. Retry after {retry_after} seconds.")

def handle_network_timeout(operation: str, timeout: int = 30):
    """
    Handle network timeout errors with user notification and logging.
    
    Use Case:
        Inform users when network operations timeout, providing clear error messages
        and logging the event for troubleshooting network connectivity issues.
    
    Args:
        operation (str): Description of the operation that timed out
        timeout (int): Timeout duration in seconds. Defaults to 30
    
    Example:
        >>> handle_network_timeout("API call to OpenAI", 60)
        # Displays error message: "Network timeout during API call to OpenAI. Please check your internet connection."
    """
    st.error(f"❌ Network timeout during {operation}. Please check your internet connection.")
    logger.error(f"Network timeout during {operation} after {timeout} seconds.")

def validate_required_fields(fields: Dict[str, Any], required_fields: list) -> tuple[bool, list]:
    """
    Validate required fields and return validation status and missing fields.
    
    Use Case:
        Check if all required fields are present in a dictionary, providing clear
        feedback on missing fields for form validation and data integrity checks.
    
    Args:
        fields (Dict[str, Any]): Dictionary containing field values to validate
        required_fields (list): List of field names that must be present and non-empty
    
    Returns:
        tuple[bool, list]: (validation_passed, list_of_missing_fields)
    
    Example:
        >>> data = {"name": "John", "age": 30}
        >>> valid, missing = validate_required_fields(data, ["name", "age", "email"])
        >>> print(f"Valid: {valid}, Missing: {missing}")
        Valid: False, Missing: ['email']
    """
    missing_fields = []
    for field in required_fields:
        if not fields.get(field):
            missing_fields.append(field)
    
    if missing_fields:
        error_msg = f"Missing required fields: {', '.join(missing_fields)}"
        st.error(f"❌ {error_msg}")
        logger.error(error_msg)
        return False, missing_fields
    
    return True, []

# Error recovery functions
def retry_operation(operation: Callable, max_retries: int = 3, delay: float = 1.0):
    """
    Retry an operation with exponential backoff for improved reliability.
    
    Use Case:
        Automatically retry failed operations with increasing delays to handle
        temporary failures, network issues, or rate limits in API calls.
    
    Args:
        operation (Callable): Function to retry on failure
        max_retries (int): Maximum number of retry attempts. Defaults to 3
        delay (float): Base delay in seconds between retries. Defaults to 1.0
    
    Returns:
        Result of the operation if successful, None if all retries fail
    
    Example:
        >>> def api_call():
        ...     # Simulate API call
        ...     raise ConnectionError("Temporary failure")
        >>> result = retry_operation(api_call, max_retries=2, delay=0.5)
        >>> print(result)
        None
    """
    for attempt in range(max_retries):
        try:
            return operation()
        except Exception as e:
            if attempt == max_retries - 1:
                raise e
            
            wait_time = delay * (2 ** attempt)
            logger.warning(f"Operation failed, retrying in {wait_time} seconds... (Attempt {attempt + 1}/{max_retries})")
            time.sleep(wait_time)
    
    return None

def fallback_operation(primary_operation: Callable, fallback_operation: Callable, *args, **kwargs):
    """
    Try primary operation, fall back to alternative if it fails.
    
    Use Case:
        Implement graceful degradation by attempting a primary operation first,
        then falling back to an alternative method if the primary fails.
    
    Args:
        primary_operation (Callable): Primary function to attempt first
        fallback_operation (Callable): Alternative function to try if primary fails
        *args: Positional arguments to pass to both operations
        **kwargs: Keyword arguments to pass to both operations
    
    Returns:
        Result from primary operation if successful, or from fallback operation
    
    Example:
        >>> def primary_search():
        ...     raise ConnectionError("Primary API down")
        >>> def fallback_search():
        ...     return "Fallback results"
        >>> result = fallback_operation(primary_search, fallback_search)
        >>> print(result)
        Fallback results
    """
    try:
        return primary_operation(*args, **kwargs)
    except Exception as e:
        logger.warning(f"Primary operation failed, trying fallback: {e}")
        try:
            return fallback_operation(*args, **kwargs)
        except Exception as fallback_error:
            logger.error(f"Both primary and fallback operations failed: {fallback_error}")
            raise fallback_error
