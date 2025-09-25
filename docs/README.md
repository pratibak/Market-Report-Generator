# Market Research Report Generator

A comprehensive AI-powered application that generates detailed market research reports, blogs, press releases, and table of contents using multiple AI models and web search capabilities.

## 🚀 Features

- **Multi-AI Integration**: Uses OpenAI, Anthropic Claude, Google Gemini, and Exa for comprehensive analysis
- **Web Search**: Automated web research using Exa API for real-time data
- **Multiple Output Formats**: Generate reports, blogs, press releases, and table of contents
- **Domain Filtering**: Include/exclude specific domains for targeted research
- **PDF Generation**: Automatic PDF creation with professional formatting
- **Streamlit Interface**: User-friendly web interface for easy interaction
- **Customizable Style Guidelines**: Tailor output to specific requirements
- **Batch Processing**: Efficient handling of large datasets
- **Token Tracking**: Monitor API usage and costs
- **🆕 Enhanced Error Handling**: Comprehensive error management with recovery suggestions
- **🆕 Configuration Validation**: Automatic validation of settings and dependencies
- **🆕 Structured Logging**: Advanced logging with file rotation and debugging
- **🆕 Auto-Recovery**: Automatic retry mechanisms and fallback operations

## 📋 Table of Contents

1. [Installation](#installation)
2. [Configuration](#configuration)
3. [Usage](#usage)
4. [Project Structure](#project-structure)
5. [API Requirements](#api-requirements)
6. [Features in Detail](#features-in-detail)

## 🛠️ Installation

### Prerequisites

- Python 3.9 or higher
- pip package manager
- Git

### Step 1: Download and Extract

```bash
# Download the project files
# Extract to your desired directory
cd imarc copy 4
```

### Step 2: Create Virtual Environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Set Up Environment Variables

**Option A: Use the Setup Script (Recommended)**
```bash
python setup_env.py
```

**Option B: Manual Setup**
Create a `.env` file in the root directory:

```bash
# Required API Keys
OPENAI_API_KEY=your_openai_api_key_here
ANTHROPIC_API_KEY=your_anthropic_api_key_here
EXA_API_KEY=your_exa_api_key_here
GEMINI_API_KEY=your_gemini_api_key_here

# Optional API Keys
PARALLEL_API_KEY=your_parallel_api_key_here
```

**Note**: You can also copy `env_template.txt` to `.env` and fill in your API keys.

## ⚙️ Configuration

### Configuration Validation

The application now includes automatic configuration validation that checks:

- ✅ API key presence and format
- ✅ Required dependencies installation
- ✅ Directory permissions
- ✅ File system access
- ✅ Python version compatibility

**Auto-Fix Capabilities**: The system can automatically fix common issues like missing directories.

### API Keys Setup

1. **OpenAI API Key**: Get from [OpenAI Platform](https://platform.openai.com/)
2. **Anthropic API Key**: Get from [Anthropic Console](https://console.anthropic.com/)
3. **Exa API Key**: Get from [Exa Search](https://exa.ai/)
4. **Google Gemini API Key**: Get from [Google AI Studio](https://makersuite.google.com/)
5. **Parallel AI API Key** (Optional): Get from [Parallel AI](https://parallelai.xyz/)

### Configuration File

The `config.py` file manages all API configurations and can be extended for additional settings.

## 🚀 Usage

### Running the Application

```bash
streamlit run main_app.py
```

The application will open in your default web browser at `http://localhost:8501`.

### Basic Usage

1. **Enter Research Topic**: Provide a detailed description of your market research topic
2. **Set Reference Date**: Choose the reference date for your research
3. **Configure Domains** (Optional):
   - Include specific domains for targeted research
   - Exclude domains to filter out unwanted sources
4. **Add Style Guidelines** (Optional): Customize the output format and tone
5. **Select Output Sections**: Choose which sections to generate
6. **Generate Report**: Click the submit button to start the process

### Advanced Features

#### Domain Filtering
- **Include Domains**: Specify trusted sources (e.g., `example.com, google.com`)
- **Exclude Domains**: Filter out unwanted sources
- **Automatic Cleaning**: Domains are automatically cleaned and normalized

#### Style Guidelines
- **Report Style**: Customize the main report format
- **Blog Style**: Define blog post requirements
- **Press Release Style**: Set press release specifications
- **TOC Guidelines**: Customize table of contents format

#### Output Options
- ✅ **Report Description**: Comprehensive market analysis
- ✅ **Table of Contents**: Structured document outline
- ✅ **Blog Post**: SEO-optimized blog content
- ✅ **Press Release**: Professional press release

## 📁 Project Structure

```
market-research-generator/
├── 📁 docs/                           # Documentation and guides
│   ├── README.md                      # Main project documentation
│   ├── ERROR_HANDLING_GUIDE.md        # Error handling guide
│   ├── prompts.md                     # AI prompt templates
│   └── report_writer_styles.md        # Style guidelines
│
├── 📁 logs/                           # Application logs
│   ├── app.log                        # General application logs
│   ├── errors.log                     # Error-specific logs
│   └── [component].log                # Component-specific logs
│
├── 📁 tests/                          # Test files and utilities
│   └── [test_*.py]                    # Test files
│
├── 📁 pipeline/                       # Core processing modules
│   ├── query_generator.py             # Search query generation
│   ├── web_search.py                  # Web search functionality
│   ├── parallel_search.py             # Parallel AI search
│   ├── relevance_analyzer.py          # Content relevance analysis
│   ├── report_writer.py               # Report generation
│   ├── word_generator.py              # Word document creation
│   ├── token_tracker.py               # API usage tracking
│   ├── types.py                       # Data models and types
│   ├── error_handler.py               # 🆕 Centralized error handling
│   ├── config_validator.py            # 🆕 Configuration validation
│   └── logger_config.py               # 🆕 Logging configuration
│
├── 📁 output/                         # Generated reports
│   └── [market_name]/                 # Organized by market
│       ├── report.docx
│       ├── sources.txt
│       └── model_usage_summary.json
│
├── 🐍 main_app.py                     # Main Streamlit application
├── 🐍 config.py                       # Configuration and API keys
├── 🐍 config_editor.py                # Configuration editor utility
├── 🐍 setup_env.py                    # Environment setup script
└── 📋 requirements.txt                # Python dependencies
```

## 🔑 API Requirements

### Required APIs

| Service | Purpose | Rate Limits | Cost |
|---------|---------|-------------|------|
| OpenAI | Query generation, content analysis | Varies by plan | Pay-per-token |
| Anthropic Claude | Content synthesis, report writing | Varies by plan | Pay-per-token |
| Exa | Web search and content retrieval | Varies by plan | Pay-per-search |
| Google Gemini | Final report generation | Varies by plan | Pay-per-token |

### Optional APIs

| Service | Purpose | Rate Limits | Cost |
|---------|---------|-------------|------|
| Parallel AI | AI-powered search (alternative to Exa) | Varies by plan | Pay-per-search |

### Search Providers

The application supports two search providers:
- **Exa** (default): Traditional web search with domain filtering
- **Parallel AI**: AI-powered search with enhanced content understanding

You can switch between providers in the sidebar configuration.

## 🎯 Features in Detail

### 1. Intelligent Query Generation
- Generates 5 targeted search queries based on research topic
- Optimizes queries for better search results
- Considers domain inclusion/exclusion filters

### 2. Web Search and Content Retrieval
- Uses Exa API for high-quality web search
- Retrieves relevant content from specified domains
- Handles pagination and result filtering

### 3. Content Relevance Analysis
- AI-powered relevance scoring for each document
- Automatic filtering of low-quality content
- Key point extraction from relevant sources

### 4. Multi-Format Report Generation
- **Market Research Report**: Comprehensive analysis with executive summary
- **Blog Post**: SEO-optimized content for web publishing
- **Press Release**: Professional format for media distribution
- **Table of Contents**: Structured document outline

### 5. PDF Generation
- Professional formatting with ReportLab
- Customizable styling and branding
- Automatic table of contents generation
- High-quality output suitable for business use

### 6. Progress Tracking
- Real-time progress indicators
- Detailed status updates
- Error reporting and recovery

## 🆕 Enhanced Error Handling & Troubleshooting

### Comprehensive Error Management

The application now includes a sophisticated error handling system that provides:

- **Structured Error Logging**: All errors are logged with context and timestamps
- **User-Friendly Messages**: Clear, actionable error messages
- **Recovery Suggestions**: Automatic suggestions for fixing common issues
- **Error Categorization**: Errors are categorized for better troubleshooting
- **Retry Mechanisms**: Automatic retry with exponential backoff
- **Fallback Operations**: Alternative approaches when primary operations fail

### Error Categories

1. **API Key Errors**: Missing or invalid API keys
2. **Network Errors**: Connection issues and timeouts
3. **Rate Limit Errors**: API quota exceeded
4. **Validation Errors**: Invalid input parameters
5. **PDF Generation Errors**: ReportLab and file system issues

### Automatic Recovery

- **Auto-Retry**: Failed operations are automatically retried
- **Fallback Providers**: Automatic switching between search providers
- **Configuration Auto-Fix**: Automatic creation of missing directories
- **Graceful Degradation**: Application continues with reduced functionality

## 🆕 Logging & Debugging

### Advanced Logging System

- **Structured Logging**: JSON-formatted logs for easy parsing
- **File Rotation**: Automatic log file management
- **Component-Specific Logs**: Separate logs for each module
- **Colored Console Output**: Easy-to-read terminal output
- **Log Statistics**: Monitor log file sizes and cleanup

### Debug Mode

Enable debug mode for detailed logging:

```python
from pipeline.logger_config import enable_debug_mode
enable_debug_mode()
```

### Log Management

- **Automatic Cleanup**: Old log files are automatically removed
- **Size Monitoring**: Log file sizes are tracked and managed
- **Performance Metrics**: Log performance statistics

## 🔧 Troubleshooting

### Common Issues

1. **API Key Errors**: Use the configuration validation to check API keys
2. **Network Issues**: Check internet connection and firewall settings
3. **Memory Issues**: Close other applications if processing large datasets
4. **PDF Generation Errors**: Verify ReportLab installation and permissions

### Debug Tools

- **Configuration Validator**: Automatic validation of all settings
- **Error Handler**: Comprehensive error logging and recovery
- **Log Analyzer**: Structured log analysis and statistics
- **Test Suite**: Automated testing of all components

### Getting Help

1. Check the [Error Handling Guide](docs/ERROR_HANDLING_GUIDE.md)
2. Review the application logs in the `logs/` directory
3. Use the built-in configuration validation
4. Test individual components using the test suite








