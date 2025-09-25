"""
Logging Configuration Module for Market Research Report Generator

This module provides comprehensive logging configuration with different log levels,
file rotation, and structured logging for debugging and monitoring.
"""

import logging
import logging.handlers
import os
import sys
from datetime import datetime
from typing import Optional, Dict, Any
import json
from pathlib import Path

class StructuredFormatter(logging.Formatter):
    """Custom formatter for structured logging."""
    
    def format(self, record):
        # Create structured log entry
        log_entry = {
            'timestamp': datetime.fromtimestamp(record.created).isoformat(),
            'level': record.levelname,
            'logger': record.name,
            'module': record.module,
            'function': record.funcName,
            'line': record.lineno,
            'message': record.getMessage(),
            'thread': record.thread,
            'process': record.process
        }
        
        # Add exception info if present
        if record.exc_info:
            log_entry['exception'] = self.formatException(record.exc_info)
        
        # Add extra fields if present
        if hasattr(record, 'extra_fields'):
            log_entry.update(record.extra_fields)
        
        return json.dumps(log_entry, ensure_ascii=False, default=str)

class ColoredFormatter(logging.Formatter):
    """Colored formatter for console output."""
    
    COLORS = {
        'DEBUG': '\033[36m',      # Cyan
        'INFO': '\033[32m',       # Green
        'WARNING': '\033[33m',    # Yellow
        'ERROR': '\033[31m',      # Red
        'CRITICAL': '\033[35m',   # Magenta
        'RESET': '\033[0m'        # Reset
    }
    
    def format(self, record):
        color = self.COLORS.get(record.levelname, self.COLORS['RESET'])
        reset = self.COLORS['RESET']
        
        # Format the message with colors
        formatted = super().format(record)
        return f"{color}{formatted}{reset}"

class LoggerConfig:
    """Centralized logging configuration for the application."""
    
    def __init__(self, log_dir: str = "logs"):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(exist_ok=True)
        
        # Default log levels
        self.default_level = logging.INFO
        self.console_level = logging.INFO
        self.file_level = logging.DEBUG
        
        # Log file settings
        self.max_file_size = 10 * 1024 * 1024  # 10MB
        self.backup_count = 5
        
        # Initialize loggers
        self._setup_loggers()
    
    def _setup_loggers(self):
        """Set up all application loggers."""
        # Root logger configuration
        root_logger = logging.getLogger()
        root_logger.setLevel(logging.DEBUG)
        
        # Clear existing handlers
        root_logger.handlers.clear()
        
        # Create handlers
        console_handler = self._create_console_handler()
        file_handler = self._create_file_handler()
        error_handler = self._create_error_handler()
        
        # Add handlers to root logger
        root_logger.addHandler(console_handler)
        root_logger.addHandler(file_handler)
        root_logger.addHandler(error_handler)
        
        # Set up specific loggers
        self._setup_component_loggers()
    
    def _create_console_handler(self) -> logging.Handler:
        """Create console handler with colored output."""
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(self.console_level)
        
        # Use colored formatter for console
        formatter = ColoredFormatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%H:%M:%S'
        )
        console_handler.setFormatter(formatter)
        
        return console_handler
    
    def _create_file_handler(self) -> logging.Handler:
        """Create rotating file handler for general logs."""
        log_file = self.log_dir / "app.log"
        
        file_handler = logging.handlers.RotatingFileHandler(
            log_file,
            maxBytes=self.max_file_size,
            backupCount=self.backup_count,
            encoding='utf-8'
        )
        file_handler.setLevel(self.file_level)
        
        # Use structured formatter for file logs
        formatter = StructuredFormatter()
        file_handler.setFormatter(formatter)
        
        return file_handler
    
    def _create_error_handler(self) -> logging.Handler:
        """Create separate handler for error logs."""
        error_file = self.log_dir / "errors.log"
        
        error_handler = logging.handlers.RotatingFileHandler(
            error_file,
            maxBytes=self.max_file_size,
            backupCount=self.backup_count,
            encoding='utf-8'
        )
        error_handler.setLevel(logging.ERROR)
        
        # Use structured formatter for error logs
        formatter = StructuredFormatter()
        error_handler.setFormatter(formatter)
        
        return error_handler
    
    def _setup_component_loggers(self):
        """Set up loggers for specific components."""
        components = [
            'pipeline.query_generator',
            'pipeline.web_search',
            'pipeline.parallel_search',
            'pipeline.relevance_analyzer',
            'pipeline.report_writer',
            'pipeline.pdf_generator',
            'pipeline.token_tracker',
            'pipeline.error_handler',
            'pipeline.config_validator',
            'main_app'
        ]
        
        for component in components:
            logger = logging.getLogger(component)
            logger.setLevel(logging.DEBUG)
            # Don't propagate to root logger to avoid duplicate logs
            logger.propagate = False
    
    def setup_component_logger(self, component_name: str, log_file: Optional[str] = None) -> logging.Logger:
        """Set up a logger for a specific component."""
        logger = logging.getLogger(component_name)
        
        if log_file:
            # Create component-specific log file
            log_path = self.log_dir / log_file
            
            handler = logging.handlers.RotatingFileHandler(
                log_path,
                maxBytes=self.max_file_size,
                backupCount=self.backup_count,
                encoding='utf-8'
            )
            handler.setLevel(logging.DEBUG)
            
            # Use structured formatter
            formatter = StructuredFormatter()
            handler.setFormatter(formatter)
            
            logger.addHandler(handler)
        
        return logger
    
    def set_log_level(self, level: str, component: Optional[str] = None):
        """Set log level for a specific component or globally."""
        numeric_level = getattr(logging, level.upper(), None)
        if not isinstance(numeric_level, int):
            raise ValueError(f"Invalid log level: {level}")
        
        if component:
            logger = logging.getLogger(component)
            logger.setLevel(numeric_level)
        else:
            # Set global level
            root_logger = logging.getLogger()
            root_logger.setLevel(numeric_level)
            
            # Update console handler level
            for handler in root_logger.handlers:
                if isinstance(handler, logging.StreamHandler) and handler.stream == sys.stdout:
                    handler.setLevel(numeric_level)
    
    def enable_debug_mode(self):
        """Enable debug mode with verbose logging."""
        self.set_log_level('DEBUG')
        self.console_level = logging.DEBUG
        
        # Update console handler
        root_logger = logging.getLogger()
        for handler in root_logger.handlers:
            if isinstance(handler, logging.StreamHandler) and handler.stream == sys.stdout:
                handler.setLevel(logging.DEBUG)
    
    def disable_debug_mode(self):
        """Disable debug mode and return to normal logging."""
        self.set_log_level('INFO')
        self.console_level = logging.INFO
        
        # Update console handler
        root_logger = logging.getLogger()
        for handler in root_logger.handlers:
            if isinstance(handler, logging.StreamHandler) and handler.stream == sys.stdout:
                handler.setLevel(logging.INFO)
    
    def get_log_stats(self) -> Dict[str, Any]:
        """Get logging statistics."""
        log_files = list(self.log_dir.glob("*.log"))
        
        stats = {
            'log_directory': str(self.log_dir),
            'total_log_files': len(log_files),
            'log_files': [],
            'total_size': 0
        }
        
        for log_file in log_files:
            try:
                size = log_file.stat().st_size
                stats['total_size'] += size
                stats['log_files'].append({
                    'name': log_file.name,
                    'size': size,
                    'size_mb': round(size / (1024 * 1024), 2),
                    'modified': datetime.fromtimestamp(log_file.stat().st_mtime).isoformat()
                })
            except Exception as e:
                stats['log_files'].append({
                    'name': log_file.name,
                    'error': str(e)
                })
        
        return stats
    
    def cleanup_old_logs(self, days_to_keep: int = 30):
        """Clean up log files older than specified days."""
        from datetime import timedelta
        
        cutoff_date = datetime.now() - timedelta(days=days_to_keep)
        deleted_count = 0
        
        for log_file in self.log_dir.glob("*.log.*"):  # Backup files
            try:
                if datetime.fromtimestamp(log_file.stat().st_mtime) < cutoff_date:
                    log_file.unlink()
                    deleted_count += 1
            except Exception as e:
                logging.warning(f"Could not delete old log file {log_file}: {e}")
        
        logging.info(f"Cleaned up {deleted_count} old log files")
        return deleted_count

# Global logger configuration instance
logger_config = LoggerConfig()

def setup_logging(component_name: str, log_file: Optional[str] = None) -> logging.Logger:
    """
    Set up logging for a specific component with file and console handlers.
    
    Use Case:
        Initialize logging configuration for individual components, ensuring
        proper log file management and console output for debugging and monitoring.
    
    Args:
        component_name (str): Name of the component for logging identification
        log_file (Optional[str]): Custom log file name. Defaults to component_name.log
    
    Returns:
        logging.Logger: Configured logger instance for the component
    
    Example:
        >>> logger = setup_logging("web_search", "custom_search.log")
        >>> logger.info("Web search component initialized")
        # Logs to both console and custom_search.log file
    """
    return logger_config.setup_component_logger(component_name, log_file)

def get_logger(component_name: str) -> logging.Logger:
    """
    Get a logger instance for a specific component.
    
    Use Case:
        Retrieve an existing logger instance for a component, allowing
        multiple parts of the code to use the same logging configuration.
    
    Args:
        component_name (str): Name of the component to get logger for
    
    Returns:
        logging.Logger: Logger instance for the specified component
    
    Example:
        >>> logger = get_logger("query_generator")
        >>> logger.info("Processing search query")
        # Uses existing logging configuration for query_generator component
    """
    return logging.getLogger(component_name)

def set_log_level(level: str, component: Optional[str] = None):
    """
    Set log level for a component or globally across all loggers.
    
    Use Case:
        Dynamically adjust logging verbosity for debugging or production,
        allowing fine-grained control over log output levels.
    
    Args:
        level (str): Log level to set (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        component (Optional[str]): Specific component to set level for. Defaults to None (global)
    
    Example:
        >>> set_log_level("DEBUG", "web_search")
        >>> set_log_level("INFO")  # Set global level
        # web_search component now logs DEBUG messages, others use INFO level
    """
    logger_config.set_log_level(level, component)

def enable_debug_mode():
    """
    Enable debug mode for enhanced logging and troubleshooting.
    
    Use Case:
        Activate detailed logging for development and debugging purposes,
        providing comprehensive information about application behavior.
    
    Example:
        >>> enable_debug_mode()
        >>> logger = get_logger("test_component")
        >>> logger.debug("This debug message will now be visible")
        # Debug messages are now logged and displayed
    """
    logger_config.enable_debug_mode()

def disable_debug_mode():
    """
    Disable debug mode to reduce logging verbosity.
    
    Use Case:
        Deactivate detailed logging for production environments,
        reducing log file sizes and improving performance.
    
    Example:
        >>> disable_debug_mode()
        >>> logger = get_logger("test_component")
        >>> logger.debug("This debug message will not be visible")
        # Debug messages are now filtered out
    """
    logger_config.disable_debug_mode()

def get_log_stats() -> Dict[str, Any]:
    """
    Get comprehensive logging statistics and file information.
    
    Use Case:
        Monitor logging system health, track log file sizes, and identify
        potential issues with log management and storage.
    
    Returns:
        Dict[str, Any]: Dictionary containing log statistics including file counts, sizes, and metadata
    
    Example:
        >>> stats = get_log_stats()
        >>> print(f"Total log files: {stats['total_log_files']}")
        >>> print(f"Total size: {stats['total_size_mb']:.2f} MB")
        Total log files: 5
        Total size: 12.45 MB
    """
    return logger_config.get_log_stats()

def cleanup_logs(days_to_keep: int = 30):
    """
    Clean up old log files to manage storage and maintain system performance.
    
    Use Case:
        Automatically remove outdated log files to prevent disk space issues
        and maintain organized log management for long-running applications.
    
    Args:
        days_to_keep (int): Number of days to retain log files. Defaults to 30
    
    Returns:
        int: Number of log files that were deleted
    
    Example:
        >>> deleted_count = cleanup_logs(days_to_keep=7)
        >>> print(f"Cleaned up {deleted_count} old log files")
        Cleaned up 15 old log files
    """
    return logger_config.cleanup_old_logs(days_to_keep)

# Convenience function for quick setup
def quick_setup():
    """
    Quick setup for basic logging configuration.
    
    Use Case:
        Initialize basic logging setup for simple applications or testing,
        providing a minimal configuration without detailed customization.
    
    Returns:
        LoggerConfig: Basic logger configuration instance
    
    Example:
        >>> config = quick_setup()
        >>> logger = config.setup_component_logger("test")
        >>> logger.info("Quick logging setup complete")
        # Basic logging is now configured and ready to use
    """
    return logger_config

# Example usage:
if __name__ == "__main__":
    # Set up logging
    setup_logging("test_component", "test.log")
    
    # Get logger
    logger = get_logger("test_component")
    
    # Test logging
    logger.info("Logging system initialized successfully")
    logger.debug("Debug message")
    logger.warning("Warning message")
    logger.error("Error message")
    
    # Show stats
    stats = get_log_stats()
    print(f"Log stats: {json.dumps(stats, indent=2)}")
