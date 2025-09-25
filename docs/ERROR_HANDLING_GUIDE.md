# Error Handling Guide

## Overview
This comprehensive guide covers the enhanced error handling system for the Market Research Report Generator application. The new system provides structured error logging, user-friendly messages, and automatic recovery suggestions.

## 🆕 New Error Handling Features

### 1. **Centralized Error Management**
- All errors are logged with context and timestamps
- Errors are automatically categorized for better troubleshooting
- User-friendly error messages with actionable suggestions

### 2. **Automatic Recovery**
- Failed operations are automatically retried with exponential backoff
- Fallback operations when primary methods fail
- Configuration issues are automatically fixed when possible

### 3. **Structured Logging**
- JSON-formatted logs for easy parsing and analysis
- Component-specific logging with file rotation
- Error tracking with unique error IDs

## 📋 Error Categories

### 1. **API Key Errors** (`api_key_missing`)
**Description**: Missing or invalid API keys for required services.

**Common Causes**:
- Missing `.env` file
- Incorrect API key format
- Expired or revoked API keys
- Environment variables not loaded

**Recovery Suggestions**:
- Check your `.env` file for missing API keys
- Verify API keys are correctly formatted
- Ensure API keys have proper permissions
- Restart the application after updating keys

**Example Error**:
```
❌ Error ERR_0001: OpenAI API key is missing. Please add it to your .env file.
```

### 2. **Network Errors** (`network_error`)
**Description**: Connection issues, timeouts, and network-related problems.

**Common Causes**:
- Internet connection issues
- Firewall blocking connections
- DNS resolution problems
- API service outages

**Recovery Suggestions**:
- Check your internet connection
- Verify firewall settings
- Try using a different network
- Check API service status

**Example Error**:
```
❌ Error ERR_0002: Network timeout during web search. Please check your internet connection.
```

### 3. **Rate Limit Errors** (`rate_limit`)
**Description**: API quota exceeded or rate limiting issues.

**Common Causes**:
- Too many API requests
- Exceeded monthly quota
- Rate limit exceeded for specific endpoints

**Recovery Suggestions**:
- Wait a few minutes before retrying
- Check your API usage limits
- Consider upgrading your API plan
- Implement request throttling

**Example Error**:
```
⚠️ Rate limit exceeded for OpenAI API. Please wait 60 seconds before retrying.
```

### 4. **Validation Errors** (`invalid_input`)
**Description**: Invalid input parameters or data format issues.

**Common Causes**:
- Missing required fields
- Invalid data formats
- Special characters in input
- Empty or null values

**Recovery Suggestions**:
- Review your input parameters
- Check for special characters
- Ensure required fields are filled
- Validate data formats

**Example Error**:
```
❌ Error ERR_0003: Invalid input for research topic. Please check your parameters.
```

### 5. **PDF Generation Errors** (`pdf_generation`)
**Description**: Issues with PDF creation and file system operations.

**Common Causes**:
- Insufficient disk space
- Missing ReportLab installation
- File permission issues
- Font availability problems

**Recovery Suggestions**:
- Check available disk space
- Verify ReportLab installation
- Ensure output directory permissions
- Install required fonts

**Example Error**:
```
❌ Error ERR_0004: PDF generation failed. Please check the logs for details.
```

## 🔧 Error Recovery Mechanisms

### 1. **Automatic Retry**
The system automatically retries failed operations with exponential backoff:

```python
# Example retry configuration
max_retries = 3
initial_delay = 1.0  # seconds
max_delay = 10.0     # seconds

# Retry attempts: 1s, 2s, 4s delays
```

### 2. **Fallback Operations**
When primary operations fail, the system automatically tries alternatives:

- **Search Provider Fallback**: If Parallel AI fails, automatically switch to Exa
- **API Fallback**: If one AI model fails, try alternative models
- **File System Fallback**: If primary directory fails, use backup locations

### 3. **Configuration Auto-Fix**
The system can automatically fix common configuration issues:

- Create missing directories
- Generate `.env` file from template
- Set default permissions
- Validate file paths

## 📊 Error Monitoring & Analysis

### 1. **Error Dashboard**
Access error statistics and monitoring:

```python
from pipeline.error_handler import error_handler

# Get error summary
summary = error_handler.get_error_summary()
print(f"Total errors: {summary['total_errors']}")
print(f"Error types: {summary['error_types']}")
```

### 2. **Log Analysis**
Structured logs provide detailed error information:

```json
{
  "timestamp": "2025-01-01T12:00:00",
  "level": "ERROR",
  "logger": "pipeline.web_search",
  "module": "web_search",
  "function": "fetch_exa_results",
  "line": 115,
  "message": "Error calling Exa API: Connection timeout",
  "thread": 12345,
  "process": 67890
}
```

### 3. **Performance Metrics**
Monitor error rates and recovery success:

- Error frequency by category
- Recovery success rates
- Time to resolution
- Impact on user experience

## 🛠️ Troubleshooting Tools

### 1. **Configuration Validator**
Automatically validate all configuration settings:

```python
from pipeline.config_validator import validate_configuration

# Run full validation
status = validate_configuration()
if status:
    print("✅ Configuration is valid")
else:
    print("❌ Configuration issues found")
```

### 2. **Error Handler Utilities**
Use built-in error handling functions:

```python
from pipeline.error_handler import (
    handle_api_key_error,
    handle_rate_limit_error,
    handle_network_timeout,
    validate_required_fields
)

# Check API key
if not handle_api_key_error("OpenAI", os.getenv("OPENAI_API_KEY")):
    # Handle missing API key
    pass

# Validate required fields
fields = {"topic": "Market Research", "date": "2025-01-01"}
required = ["topic", "date", "format"]
is_valid, missing = validate_required_fields(fields, required)
```

### 3. **Logging Configuration**
Enable debug mode for detailed logging:

```python
from pipeline.logger_config import enable_debug_mode, get_log_stats

# Enable debug mode
enable_debug_mode()

# Get logging statistics
stats = get_log_stats()
print(f"Log files: {stats['total_log_files']}")
print(f"Total size: {stats['total_size']} bytes")
```

## 🚨 Common Error Scenarios

### Scenario 1: Missing API Keys
**Symptoms**: Application fails to start or shows authentication errors.

**Diagnosis**:
```bash
# Check environment variables
python -c "import os; print('OPENAI_API_KEY:', bool(os.getenv('OPENAI_API_KEY')))"
```

**Solution**:
1. Create `.env` file from template
2. Add missing API keys
3. Restart application
4. Use configuration validator

### Scenario 2: Network Timeouts
**Symptoms**: Slow response times or connection errors.

**Diagnosis**:
```bash
# Test network connectivity
ping api.openai.com
curl -I https://api.openai.com
```

**Solution**:
1. Check internet connection
2. Verify firewall settings
3. Try different network
4. Check API service status

### Scenario 3: Rate Limit Exceeded
**Symptoms**: API errors with rate limit messages.

**Diagnosis**:
```bash
# Check API usage
# Review application logs for rate limit errors
```

**Solution**:
1. Wait for rate limit reset
2. Implement request throttling
3. Upgrade API plan if needed
4. Use fallback providers

### Scenario 4: PDF Generation Failure
**Symptoms**: Reports fail to generate or PDF creation errors.

**Diagnosis**:
```bash
# Check disk space
df -h

# Check ReportLab installation
python -c "import reportlab; print('ReportLab version:', reportlab.Version)"
```

**Solution**:
1. Free up disk space
2. Reinstall ReportLab
3. Check file permissions
4. Verify font availability

## 🔍 Debug Mode

### Enable Debug Mode
For detailed troubleshooting, enable debug mode:

```python
from pipeline.logger_config import enable_debug_mode

# Enable debug mode
enable_debug_mode()

# This will show:
# - Detailed API requests/responses
# - Internal processing steps
# - Performance metrics
# - Error context information
```

### Debug Information
Debug mode provides:

- **API Calls**: Detailed request/response logging
- **Processing Steps**: Step-by-step execution tracking
- **Performance Metrics**: Timing and resource usage
- **Error Context**: Full error context and stack traces

## 📞 Getting Help

### 1. **Self-Service Troubleshooting**
- Use the configuration validator
- Check the error handling guide
- Review application logs
- Test individual components

### 2. **Error Reporting**
When reporting issues, include:

- Error ID (e.g., ERR_0001)
- Error message and context
- Steps to reproduce
- System information
- Log files (if applicable)

### 3. **Support Resources**
- [Main README](README.md)
- [Project Structure](PROJECT_STRUCTURE.md)
- Application logs in `logs/` directory
- Configuration validation results

## 🎯 Best Practices

### 1. **Prevention**
- Validate configuration before starting
- Monitor API usage and limits
- Implement proper error handling
- Use fallback mechanisms

### 2. **Monitoring**
- Enable structured logging
- Monitor error rates
- Track performance metrics
- Set up alerts for critical errors

### 3. **Recovery**
- Implement automatic retries
- Use fallback operations
- Provide user feedback
- Log recovery attempts

### 4. **Documentation**
- Document error scenarios
- Maintain troubleshooting guides
- Update error messages
- Share lessons learned

---

**Last Updated**: [Current Date]  
**Version**: 2.0  
**Maintainer**: [Your Name/Organization] 