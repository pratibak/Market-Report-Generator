# Market Research Report Generator

An enhanced AI-powered market research report generator that creates comprehensive reports, blogs, press releases, and table of contents based on web search results.

## 🚀 New Features

### Configuration Management
- **Centralized Configuration**: All style guidelines and settings are now stored in `config.py`
- **Editable Guidelines**: Users can edit style guidelines directly in the sidebar
- **Persistent Settings**: Configuration changes persist across sessions
- **Domain Filtering**: Advanced domain inclusion/exclusion options

### Enhanced UI
- **Sidebar Configuration**: All configuration options moved to sidebar for better organization
- **Domain Filtering**: Include/exclude domains moved to sidebar for easy access
- **Removed New Conversation Button**: Streamlined interface without unnecessary buttons
- **Expandable Sections**: Configuration options organized in collapsible sections

## 📁 File Structure

```
├── main_app.py              # Main Streamlit application
├── config.py                # Configuration file with all settings
├── config_editor.py         # Standalone configuration editor
├── pipeline/               # Core processing modules
│   ├── query_generator.py
│   ├── web_search.py
│   ├── relevance_analyzer.py
│   ├── report_writer.py
│   └── pdf_generator.py
└── requirements.txt
```

## ⚙️ Configuration Options

### Style Guidelines (Editable in Sidebar)
- **Report Style Guidelines**: Format and structure for main reports
- **Blog Style Guidelines**: Format for blog posts
- **Press Release Style Guidelines**: Format for press releases
- **Table of Contents Guidelines**: Structure for TOC generation
- **About Us**: Company information for press releases

### Domain Filtering
- **Include Domains**: Specify domains to prioritize in search results
- **Exclude Domains**: Specify domains to exclude from search results
- **Default Excluded Domains**: Pre-configured list of low-quality domains

### Content Filtering
- **Minimum Content Length**: Filter out documents with insufficient content
- **SEO Farm Detection**: Automatic filtering of low-quality content sources

## 🎯 How to Use

### Running the Main Application
```bash
streamlit run main_app.py
```

### Running the Configuration Editor
```bash
streamlit run config_editor.py
```

### Basic Workflow
1. **Configure Settings**: Use the sidebar to adjust style guidelines and domain filtering
2. **Enter Research Topic**: Provide your market research query
3. **Set Reference Date**: Choose the reference date for the report
4. **Select Output Sections**: Choose which sections to generate (Report, TOC, Blog, Press Release)
5. **Generate Report**: Click "Generate Report" to start the process
6. **Download Results**: Download PDF, JSON, and source files

### Advanced Configuration

#### Editing Style Guidelines
1. Expand "Edit Style Guidelines" in the sidebar
2. Modify the text areas for each section
3. Changes are automatically applied to the next report generation

#### Domain Filtering
1. **Include Domains**: Add domains you want to prioritize (e.g., "example.com, google.com")
2. **Exclude Domains**: Add domains you want to exclude (e.g., "spam.com, lowquality.com")
3. **View Default Exclusions**: Expand "Default Excluded Domains" to see pre-configured exclusions

#### Using the Configuration Editor
1. Run `streamlit run config_editor.py`
2. Use tabs to navigate between different configuration sections
3. Edit settings in dedicated text areas
4. Export/import configurations as JSON files

## 🔧 Configuration File Structure

The `config.py` file contains:

```python
# Style Guidelines
STYLE_GUIDELINES = """..."""
BLOG_STYLE_GUIDELINES = """..."""
PRESS_RELEASE_STYLE_GUIDELINES = """..."""
TOC_GUIDELINES = """..."""
ABOUT_US = """..."""

# Domain Settings
DEFAULT_EXCLUDE_DOMAINS = [
    'quora.com', 'medium.com', 'reddit.com', ...
]

# Content Filtering
MIN_CONTENT_LENGTH = 300
```

## 📊 Output Sections

### Report Description
Comprehensive market analysis with:
- Market overview and size
- Key insights and trends
- Market segmentation
- Competitive landscape
- Regional analysis

### Table of Contents
Structured TOC following standard market research format with:
- Executive summary
- Market analysis
- Regional breakdowns
- Competitive landscape
- Appendices

### Blog Post
Engaging blog content with:
- Compelling opening
- Challenge analysis
- Solution focus
- Future outlook
- Call to action

### Press Release
Professional press release with:
- Headline templates
- Market data
- Key findings
- Company information

## 🌐 Domain Filtering Features

### Include Domains
- Prioritize specific domains in search results
- Useful for industry-specific sources
- Format: "domain1.com, domain2.com"

### Exclude Domains
- Filter out unwanted domains
- Combines with default exclusions
- Format: "spam.com, lowquality.com"

### Default Exclusions
Pre-configured list of low-quality domains:
- Social media platforms
- E-commerce sites
- Question-answer sites
- User-generated content sites

## 📁 File Outputs

Each report generation creates a folder with:
- `web_search_results_raw.txt` - Raw search results
- `web_search_results_filtered.txt` - Filtered results
- `sources.txt` - List of sources used
- `market_research_report_*.pdf` - PDF report
- `model_usage_summary.json` - Usage statistics
- `sources_*.json` - Source URLs in JSON format

## 🔄 Configuration Persistence

- Configuration changes in the sidebar persist during the session
- Use the configuration editor for permanent changes
- Export/import configurations as JSON files
- Default settings are always available as fallback

## 🚀 Tips for Best Results

1. **Customize Style Guidelines**: Adjust the style guidelines to match your brand voice
2. **Use Domain Filtering**: Include industry-specific domains for better results
3. **Exclude Low-Quality Sources**: Add domains that typically provide poor content
4. **Adjust Content Length**: Modify minimum content length based on your needs
5. **Test Different Queries**: Experiment with different research topics

## 🛠️ Troubleshooting

### Common Issues
- **No Results**: Check domain filtering settings
- **Poor Quality Content**: Adjust minimum content length
- **Missing Sections**: Ensure all required sections are selected
- **Configuration Not Saving**: Use the configuration editor for permanent changes

### Performance Tips
- Use specific domain inclusions for faster, more relevant results
- Exclude known low-quality domains
- Adjust content length filters based on your needs
- Use the configuration editor for bulk changes

## 📞 Support

For issues or questions:
1. Check the configuration settings
2. Review the domain filtering options
3. Use the configuration editor for advanced settings
4. Export your configuration for backup

---

**Note**: This application requires API keys for OpenAI, Anthropic, Exa, and Gemini services. Ensure all environment variables are properly set before running.
