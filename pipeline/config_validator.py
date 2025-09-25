"""
Configuration Validation Module for Market Research Report Generator

This module validates all configuration settings, API keys, and dependencies
before the application starts to prevent runtime errors.
"""

import os
import logging
from typing import Dict, List, Tuple, Optional
from dotenv import load_dotenv
import streamlit as st
from .error_handler import error_handler, handle_api_key_error

logger = logging.getLogger(__name__)

class ConfigValidator:
    """Validates application configuration and dependencies."""
    
    def __init__(self):
        self.load_dotenv()
        self.validation_results = {}
        self.required_api_keys = [
            'OPENAI_API_KEY',
            'ANTHROPIC_API_KEY', 
            'EXA_API_KEY',
            'GEMINI_API_KEY'
        ]
        self.optional_api_keys = [
            'PARALLEL_API_KEY'
        ]
        self.required_directories = [
            'output',
            'logs',
            'docs'
        ]
        self.required_files = [
            'requirements.txt',
            'config.py',
            'main_app.py'
        ]
    
    def load_dotenv(self):
        """Load environment variables from .env file."""
        try:
            load_dotenv()
            logger.info("Environment variables loaded successfully")
        except Exception as e:
            logger.warning(f"Could not load .env file: {e}")
    
    def validate_all(self) -> Dict[str, bool]:
        """Run all validation checks and return results."""
        logger.info("Starting configuration validation...")
        
        self.validation_results = {
            'environment': self.validate_environment(),
            'api_keys': self.validate_api_keys(),
            'directories': self.validate_directories(),
            'files': self.validate_files(),
            'dependencies': self.validate_dependencies(),
            'permissions': self.validate_permissions()
        }
        
        overall_status = all(self.validation_results.values())
        self.validation_results['overall'] = overall_status
        
        logger.info(f"Configuration validation completed. Overall status: {overall_status}")
        return self.validation_results
    
    def validate_environment(self) -> bool:
        """Validate Python environment and version."""
        try:
            import sys
            python_version = sys.version_info
            
            if python_version.major < 3 or (python_version.major == 3 and python_version.minor < 9):
                logger.error(f"Python 3.9+ required, found {python_version.major}.{python_version.minor}")
                return False
            
            logger.info(f"Python version {python_version.major}.{python_version.minor}.{python_version.micro} is valid")
            return True
            
        except Exception as e:
            logger.error(f"Environment validation failed: {e}")
            return False
    
    def validate_api_keys(self) -> bool:
        """Validate all required API keys."""
        missing_keys = []
        invalid_keys = []
        
        # Check required API keys
        for key_name in self.required_api_keys:
            api_key = os.getenv(key_name)
            if not api_key:
                missing_keys.append(key_name)
            elif not self._is_valid_api_key(api_key, key_name):
                invalid_keys.append(key_name)
        
        # Check optional API keys
        for key_name in self.optional_api_keys:
            api_key = os.getenv(key_name)
            if api_key and not self._is_valid_api_key(api_key, key_name):
                invalid_keys.append(key_name)
        
        # Report results
        if missing_keys:
            logger.error(f"Missing required API keys: {', '.join(missing_keys)}")
            for key in missing_keys:
                st.error(f"❌ Missing required API key: {key}")
        
        if invalid_keys:
            logger.error(f"Invalid API keys: {', '.join(invalid_keys)}")
            for key in invalid_keys:
                st.warning(f"⚠️ Invalid API key format: {key}")
        
        return len(missing_keys) == 0 and len(invalid_keys) == 0
    
    def _is_valid_api_key(self, api_key: str, key_name: str) -> bool:
        """Check if an API key has a valid format."""
        if not api_key or len(api_key.strip()) < 10:
            return False
        
        # Basic format validation for different API providers
        if 'OPENAI' in key_name and not api_key.startswith('sk-'):
            return False
        elif 'ANTHROPIC' in key_name and not api_key.startswith('sk-ant-'):
            return False
        elif 'EXA' in key_name and not api_key.startswith('eyJ'):
            return False
        elif 'GEMINI' in key_name and not api_key.startswith('AIza'):
            return False
        elif 'PARALLEL' in key_name and not api_key.startswith('pk-'):
            return False
        
        return True
    
    def validate_directories(self) -> bool:
        """Validate required directories exist and are writable."""
        missing_dirs = []
        unwritable_dirs = []
        
        for dir_name in self.required_directories:
            if not os.path.exists(dir_name):
                missing_dirs.append(dir_name)
            elif not os.access(dir_name, os.W_OK):
                unwritable_dirs.append(dir_name)
        
        # Create missing directories
        for dir_name in missing_dirs:
            try:
                os.makedirs(dir_name, exist_ok=True)
                logger.info(f"Created directory: {dir_name}")
            except Exception as e:
                logger.error(f"Failed to create directory {dir_name}: {e}")
                return False
        
        # Report permission issues
        if unwritable_dirs:
            logger.error(f"Unwritable directories: {', '.join(unwritable_dirs)}")
            for dir_name in unwritable_dirs:
                st.error(f"❌ Directory not writable: {dir_name}")
            return False
        
        return True
    
    def validate_files(self) -> bool:
        """Validate required files exist."""
        missing_files = []
        
        for file_name in self.required_files:
            if not os.path.exists(file_name):
                missing_files.append(file_name)
        
        if missing_files:
            logger.error(f"Missing required files: {', '.join(missing_files)}")
            for file_name in missing_files:
                st.error(f"❌ Missing required file: {file_name}")
            return False
        
        return True
    
    def validate_dependencies(self) -> bool:
        """Validate Python dependencies are installed."""
        required_packages = [
            'streamlit',
            'openai',
            'anthropic',
            'google.generativeai',
            'exa_py',
            'requests',
            'python-dotenv',
            'reportlab',
            'pandas',
            'numpy'
        ]
        
        missing_packages = []
        
        for package in required_packages:
            try:
                __import__(package.replace('-', '_'))
            except ImportError:
                missing_packages.append(package)
        
        if missing_packages:
            logger.error(f"Missing required packages: {', '.join(missing_packages)}")
            st.error(f"❌ Missing required packages: {', '.join(missing_packages)}")
            st.info("💡 Run: pip install -r requirements.txt")
            return False
        
        return True
    
    def validate_permissions(self) -> bool:
        """Validate file and directory permissions."""
        try:
            # Test write permissions
            test_file = os.path.join('logs', 'test_permissions.log')
            with open(test_file, 'w') as f:
                f.write('test')
            os.remove(test_file)
            
            # Test output directory
            test_output = os.path.join('output', 'test.txt')
            with open(test_output, 'w') as f:
                f.write('test')
            os.remove(test_output)
            
            logger.info("Permission validation passed")
            return True
            
        except Exception as e:
            logger.error(f"Permission validation failed: {e}")
            st.error(f"❌ Permission error: {e}")
            return False
    
    def get_validation_summary(self) -> Dict[str, any]:
        """Get a summary of validation results."""
        return {
            'overall_status': self.validation_results.get('overall', False),
            'details': self.validation_results,
            'timestamp': self._get_timestamp()
        }
    
    def display_validation_results(self):
        """Display validation results in Streamlit."""
        st.subheader("🔍 Configuration Validation Results")
        
        if self.validation_results.get('overall', False):
            st.success("✅ All configuration checks passed!")
        else:
            st.error("❌ Configuration validation failed")
        
        # Display detailed results
        with st.expander("📋 Detailed Validation Results", expanded=False):
            for check_name, status in self.validation_results.items():
                if check_name == 'overall':
                    continue
                
                icon = "✅" if status else "❌"
                color = "green" if status else "red"
                st.markdown(f"{icon} **{check_name.replace('_', ' ').title()}**: {'Passed' if status else 'Failed'}")
        
        # Show recommendations for failed checks
        failed_checks = [name for name, status in self.validation_results.items() 
                        if name != 'overall' and not status]
        
        if failed_checks:
            st.warning("⚠️ **Issues Found:**")
            for check in failed_checks:
                st.markdown(f"• **{check.replace('_', ' ').title()}**: {self._get_fix_suggestion(check)}")
    
    def _get_fix_suggestion(self, check_name: str) -> str:
        """Get suggestion for fixing a failed validation check."""
        suggestions = {
            'api_keys': 'Add missing API keys to your .env file',
            'directories': 'Check directory permissions or run as administrator',
            'files': 'Ensure all required files are present in the project directory',
            'dependencies': 'Run: pip install -r requirements.txt',
            'permissions': 'Check file permissions or run as administrator',
            'environment': 'Upgrade to Python 3.9 or higher'
        }
        return suggestions.get(check_name, 'Check the logs for more details')
    
    def _get_timestamp(self) -> str:
        """Get current timestamp for validation summary."""
        from datetime import datetime
        return datetime.now().isoformat()
    
    def auto_fix_issues(self) -> bool:
        """Attempt to automatically fix common configuration issues."""
        logger.info("Attempting to auto-fix configuration issues...")
        
        fixes_applied = 0
        
        # Create missing directories
        for dir_name in self.required_directories:
            if not os.path.exists(dir_name):
                try:
                    os.makedirs(dir_name, exist_ok=True)
                    fixes_applied += 1
                    logger.info(f"Auto-created directory: {dir_name}")
                except Exception as e:
                    logger.warning(f"Could not auto-create directory {dir_name}: {e}")
        
        # Create .env template if missing
        if not os.path.exists('.env') and os.path.exists('env_template.txt'):
            try:
                import shutil
                shutil.copy('env_template.txt', '.env')
                fixes_applied += 1
                logger.info("Created .env file from template")
            except Exception as e:
                logger.warning(f"Could not create .env file: {e}")
        
        if fixes_applied > 0:
            logger.info(f"Auto-fixed {fixes_applied} configuration issues")
            return True
        
        return False

# Global validator instance
config_validator = ConfigValidator()

def validate_configuration() -> bool:
    """
    Validate configuration and return overall status.
    
    Use Case:
        Perform comprehensive validation of all configuration settings,
        checking API keys, directories, files, and dependencies for
        proper application setup and operation.
    
    Returns:
        bool: True if all validation checks pass, False otherwise
    
    Example:
        >>> if validate_configuration():
        ...     print("Configuration is valid")
        ... else:
        ...     print("Configuration has issues")
        Configuration is valid
    """
    return config_validator.validate_all()

def get_config_status() -> Dict[str, any]:
    """
    Get current configuration status and validation results.
    
    Use Case:
        Retrieve detailed information about configuration validation status,
        including individual check results and timestamps for monitoring
        and troubleshooting configuration issues.
    
    Returns:
        Dict[str, any]: Dictionary containing validation results and metadata
    
    Example:
        >>> status = get_config_status()
        >>> print(f"Overall status: {status['overall']}")
        >>> print(f"Failed checks: {[k for k, v in status['details'].items() if not v]}")
        Overall status: True
        Failed checks: ['api_keys']
    """
    return config_validator.get_validation_summary()

def display_config_status():
    """
    Display configuration status in Streamlit with detailed results.
    
    Use Case:
        Present configuration validation results in a user-friendly format
        within the Streamlit interface, showing pass/fail status and
        providing recommendations for failed checks.
    
    Example:
        >>> display_config_status()
        # Shows validation results in Streamlit with expandable details
        # and fix suggestions for failed checks
    """
    config_validator.display_validation_results()

def auto_fix_config():
    """
    Attempt to automatically fix common configuration issues.
    
    Use Case:
        Automatically resolve common configuration problems such as missing
        directories, missing .env files, and other setup issues to improve
        user experience and reduce manual troubleshooting.
    
    Returns:
        bool: True if any fixes were applied, False otherwise
    
    Example:
        >>> if auto_fix_config():
        ...     print("Some issues were automatically fixed")
        ... else:
        ...     print("No automatic fixes were needed")
        Some issues were automatically fixed
    """
    return config_validator.auto_fix_issues()
