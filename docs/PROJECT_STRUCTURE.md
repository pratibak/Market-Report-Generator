# Project Structure Documentation

## Overview
This document describes the organized structure of the Market Research Report Generator project, including the purpose of each directory and file.

## Directory Structure

```
market-research-generator/
├── 📁 docs/                           # Documentation and guides
│   ├── README.md                      # Main project documentation
│   ├── README_NEW_FEATURES.md         # New features documentation
│   ├── ERROR_HANDLING_GUIDE.md        # Error handling guide
│   ├── prompts.md                     # AI prompt templates
│   ├── report_writer_styles.md        # Style guidelines
│   └── prompts.txt                    # Text-based prompt templates
│
├── 📁 logs/                           # Application logs
│   ├── app.log                        # General application logs
│   ├── errors.log                     # Error-specific logs
│   ├── token_tracker.log              # API usage tracking
│   ├── parallel_search.log            # Parallel AI search logs
│   └── [component].log                # Component-specific logs
│
├── 📁 tests/                          # Test files and utilities
│   ├── test_parallel_response.py      # Parallel API response tests
│   ├── test_network.py                # Network connectivity tests
│   ├── test_parallel_api.py           # Parallel API integration tests
│   └── [test_*.py]                    # Other test files
│
├── 📁 pipeline/                       # Core application modules
│   ├── __init__.py                    # Package initialization
│   ├── query_generator.py             # Search query generation
│   ├── web_search.py                  # Web search functionality
│   ├── parallel_search.py             # Parallel AI search
│   ├── relevance_analyzer.py          # Content relevance analysis
│   ├── report_writer.py               # Report generation
│   ├── pdf_generator.py               # PDF creation
│   ├── token_tracker.py               # API usage tracking
│   ├── types.py                       # Data models and types
│   ├── error_handler.py               # Centralized error handling
│   ├── config_validator.py            # Configuration validation
│   └── logger_config.py               # Logging configuration
│
├── 📁 output/                         # Generated reports and outputs
│   ├── [market_name]/                 # Organized by market
│   │   ├── report.pdf                 # Generated PDF report
│   │   ├── sources.txt                # Source references
│   │   └── model_usage_summary.json   # API usage summary
│   └── output.zip                     # Archived outputs
│
├── 📁 debug/                          # Debugging and testing tools
│   ├── __init__.py                    # Package initialization
│   ├── api_test.py                    # API connectivity tests
│   ├── component_test.py              # Component functionality tests
│   ├── performance_test.py            # Performance benchmarking
│   └── run_all_tests.py               # Test suite runner
│
├── 📁 venv/                           # Python virtual environment
│   ├── bin/                           # Virtual environment binaries
│   ├── lib/                           # Installed packages
│   └── pyvenv.cfg                     # Virtual environment config
│
├── 📁 [Market_Research_Directories]/  # Individual market research outputs
│   ├── India_Air-Cooled_Heat_Exchangers_Market/
│   ├── India_Ice_Cream_and_Frozen_Dessert_Market/
│   ├── India_PVC_Ball_Valves_Market/
│   ├── Japan_Biogas_Plant_Market/
│   └── indian_silver_market/
│
├── 🐍 main_app.py                     # Main Streamlit application
├── 🐍 config.py                       # Configuration and API keys
├── 🐍 config_editor.py                # Configuration editor utility
├── 🐍 setup_env.py                    # Environment setup script
├── 📋 requirements.txt                # Python dependencies
├── 📋 env_template.txt                # Environment variables template
└── 📋 .env                            # Environment variables (create this)
```

## File Descriptions

### Core Application Files

#### `main_app.py`
- **Purpose**: Main Streamlit web application
- **Features**: User interface, form handling, report generation workflow
- **Dependencies**: All pipeline modules, Streamlit, configuration

#### `config.py`
- **Purpose**: Centralized configuration management
- **Features**: API keys, style guidelines, default settings
- **Dependencies**: Environment variables, constants

#### `config_editor.py`
- **Purpose**: Interactive configuration editor
- **Features**: Edit configuration values, validate settings
- **Dependencies**: Configuration module, Streamlit

### Pipeline Modules

#### `pipeline/query_generator.py`
- **Purpose**: Generate search queries from research topics
- **Features**: AI-powered query optimization, domain filtering
- **Dependencies**: OpenAI API, configuration

#### `pipeline/web_search.py`
- **Purpose**: Execute web searches using Exa API
- **Features**: Domain filtering, result pagination, error handling
- **Dependencies**: Exa API, requests, error handling

#### `pipeline/parallel_search.py`
- **Purpose**: Alternative search using Parallel AI
- **Features**: AI-powered search, fallback handling
- **Dependencies**: Parallel AI API, error handling

#### `pipeline/relevance_analyzer.py`
- **Purpose**: Analyze content relevance and extract key points
- **Features**: AI-powered analysis, batch processing
- **Dependencies**: OpenAI/Anthropic APIs, error handling

#### `pipeline/report_writer.py`
- **Purpose**: Generate comprehensive market research reports
- **Features**: Multi-format output, style customization
- **Dependencies**: AI APIs, configuration, error handling

#### `pipeline/pdf_generator.py`
- **Purpose**: Create professional PDF reports
- **Features**: Custom styling, table of contents, branding
- **Dependencies**: ReportLab, error handling

#### `pipeline/token_tracker.py`
- **Purpose**: Monitor API usage and costs
- **Features**: Token counting, cost estimation, usage logging
- **Dependencies**: Logging, configuration

### New Error Handling & Logging System

#### `pipeline/error_handler.py`
- **Purpose**: Centralized error handling and recovery
- **Features**: 
  - Structured error logging
  - User-friendly error messages
  - Recovery suggestions
  - Error categorization
  - Retry mechanisms
- **Dependencies**: Logging, Streamlit

#### `pipeline/config_validator.py`
- **Purpose**: Validate configuration before application start
- **Features**:
  - API key validation
  - Dependency checking
  - Directory permissions
  - Auto-fix capabilities
- **Dependencies**: Error handling, logging

#### `pipeline/logger_config.py`
- **Purpose**: Comprehensive logging configuration
- **Features**:
  - Structured logging
  - File rotation
  - Colored console output
  - Component-specific loggers
  - Log statistics and cleanup
- **Dependencies**: Python logging, pathlib

### Documentation

#### `docs/README.md`
- **Purpose**: Main project documentation
- **Content**: Installation, usage, features, troubleshooting

#### `docs/ERROR_HANDLING_GUIDE.md`
- **Purpose**: Comprehensive error handling guide
- **Content**: Common errors, solutions, debugging tools

#### `docs/prompts.md`
- **Purpose**: AI prompt templates and guidelines
- **Content**: Structured prompts for different AI models

### Testing & Debugging

#### `tests/`
- **Purpose**: Test files and utilities
- **Content**: Unit tests, integration tests, performance tests

#### `debug/`
- **Purpose**: Debugging tools and utilities
- **Content**: Component tests, API tests, performance benchmarks

### Configuration & Environment

#### `requirements.txt`
- **Purpose**: Python package dependencies
- **Content**: Required packages with versions

#### `env_template.txt`
- **Purpose**: Environment variables template
- **Content**: Required and optional environment variables

#### `.env`
- **Purpose**: Environment variables (user-created)
- **Content**: API keys and configuration values

## Organization Benefits

### 1. **Separation of Concerns**
- Core logic separated from UI
- Error handling centralized
- Configuration management isolated

### 2. **Maintainability**
- Clear module boundaries
- Consistent error handling
- Comprehensive logging

### 3. **Scalability**
- Modular architecture
- Easy to add new features
- Configurable components

### 4. **Debugging**
- Structured logging
- Error categorization
- Recovery suggestions

### 5. **User Experience**
- Clear error messages
- Recovery guidance
- Configuration validation

## Best Practices Implemented

### 1. **Error Handling**
- Centralized error management
- User-friendly error messages
- Automatic recovery suggestions
- Comprehensive logging

### 2. **Configuration**
- Environment-based configuration
- Validation before startup
- Auto-fix capabilities
- Clear error reporting

### 3. **Logging**
- Structured logging format
- File rotation and cleanup
- Component-specific loggers
- Debug mode support

### 4. **Testing**
- Organized test structure
- Component isolation
- Performance benchmarking
- Automated test running

## Future Enhancements

### 1. **Monitoring & Analytics**
- Real-time performance metrics
- API usage dashboards
- Error rate monitoring

### 2. **Automation**
- Automated testing pipelines
- Configuration deployment
- Log analysis tools

### 3. **Documentation**
- API documentation
- User guides


---


