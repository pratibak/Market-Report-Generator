import streamlit as st
import asyncio
from datetime import datetime
from pipeline.query_generator import generate_search_queries
from pipeline.web_search import fetch_exa_results
from pipeline.parallel_search import fetch_parallel_results
from pipeline.relevance_analyzer import analyze_documents_in_batches
from pipeline.report_writer import generate_final_report
from pipeline.word_generator import create_word_download
from pipeline.types import UserInput, RelevanceOutput
from dotenv import load_dotenv
from concurrent.futures import ThreadPoolExecutor
from collections import defaultdict
import time
import json
import ast
import os
import re
import nest_asyncio
import logging
from config import (
    STYLE_GUIDELINES, BLOG_STYLE_GUIDELINES, PRESS_RELEASE_STYLE_GUIDELINES, 
    TOC_GUIDELINES, ABOUT_US, DEFAULT_EXCLUDE_DOMAINS, MIN_CONTENT_LENGTH
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(filename)s - %(funcName)s - %(lineno)d - %(thread)d - %(message)s',
    handlers=[
        logging.FileHandler('main_app.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

nest_asyncio.apply()

load_dotenv()

logger.info("Starting Market Research Report Generator application")

st.set_page_config(page_title="Market Research Report Generator", layout="wide")

# --- Sidebar Configuration ---
st.sidebar.title("⚙️ Configuration")

# Domain filtering options in sidebar
st.sidebar.markdown("---")
st.sidebar.subheader("🌐 Domain Filtering")

include_domains = st.sidebar.text_input(
    "Include domains (comma separated)", 
    key="sidebar_include_domains",
    help="Enter domain names like: example.com, google.com (without http:// or www.)"
)

exclude_domains = st.sidebar.text_input(
    "Exclude domains (comma separated)", 
    key="sidebar_exclude_domains",
    help="Enter domain names like: example.com, google.com (without http:// or www.)"
)

# Show default excluded domains
with st.sidebar.expander("🚫 Default Excluded Domains", expanded=False):
    st.markdown("These domains are automatically excluded:")
    for domain in DEFAULT_EXCLUDE_DOMAINS:
        st.markdown(f"• {domain}")

# Search results configuration
st.sidebar.markdown("---")
st.sidebar.subheader("🔍 Search Configuration")

search_provider = st.sidebar.selectbox(
    "Search Provider",
    options=["exa", "parallel"],
    index=0,
    help="Choose between Exa (web search) or Parallel AI (AI-powered search)"
)

search_results_per_query = st.sidebar.slider(
    "Search results per query",
    min_value=1,
    max_value=25,
    value=5,
    step=1,
    help="Number of search results to fetch for each search query (1-25)"
)

logger.info(f"User selected search provider: {search_provider}")
logger.info(f"User set search results per query to: {search_results_per_query}")

# Main content area

# Main content area
st.title("📊 Enhanced Research Analyst")

logger.info("Setting up Streamlit form for user input")

with st.form("research_form"):
    research_query = st.text_area("Enter your market research topic", height=120, key="research_query")
    reference_date = st.date_input("Reference Date", value=datetime.today(), key="reference_date")
    
    # Style Guidelines Section
    st.markdown("---")
    st.subheader("📝 Style Guidelines")
    
    # Create tabs for different style guidelines
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📊 Report Style", "📝 Blog Style", "📰 Press Release Style", 
        "📋 TOC Guidelines", "ℹ️ About Us"
    ])
    
    with tab1:
        edited_style_guidelines = st.text_area(
            "Report Style Guidelines", 
            value=STYLE_GUIDELINES, 
            height=300,
            key="report_style_guidelines",
            help="Edit the style guidelines for the main report"
        )
    
    with tab2:
        edited_blog_style_guidelines = st.text_area(
            "Blog Style Guidelines", 
            value=BLOG_STYLE_GUIDELINES, 
            height=300,
            key="blog_style_guidelines",
            help="Edit the style guidelines for blog posts"
        )
    
    with tab3:
        edited_press_release_style_guidelines = st.text_area(
            "Press Release Style Guidelines", 
            value=PRESS_RELEASE_STYLE_GUIDELINES, 
            height=300,
            key="press_release_style_guidelines",
            help="Edit the style guidelines for press releases"
        )
    
    with tab4:
        edited_toc_guidelines = st.text_area(
            "Table of Contents Guidelines", 
            value=TOC_GUIDELINES, 
            height=300,
            key="toc_guidelines",
            help="Edit the table of contents guidelines"
        )
    
    with tab5:
        edited_about_us = st.text_area(
            "About Us", 
            value=ABOUT_US, 
            height=200,
            key="about_us",
            help="Edit the about us section for press releases"
        )
    
    # Use edited guidelines or defaults
    style_guidelines = edited_style_guidelines if edited_style_guidelines else STYLE_GUIDELINES
    blog_style_guidelines = edited_blog_style_guidelines if edited_blog_style_guidelines else BLOG_STYLE_GUIDELINES
    press_release_style_guidelines = edited_press_release_style_guidelines if edited_press_release_style_guidelines else PRESS_RELEASE_STYLE_GUIDELINES
    toc_guidelines = edited_toc_guidelines if edited_toc_guidelines else TOC_GUIDELINES
    about_us = edited_about_us if edited_about_us else ABOUT_US

    # --- Checklist for output sections ---
    st.markdown("**Select which sections to generate:**")
    gen_report = st.checkbox("Report Description", value=True, key="gen_report")
    gen_toc = st.checkbox("Table of Contents (TOC)", value=True, key="gen_toc")
    gen_blog = st.checkbox("Blog", value=True, key="gen_blog")
    gen_press_release = st.checkbox("Press Release", value=True, key="gen_press_release")

    submitted = st.form_submit_button("🔄 Generate Report")

# --- Pipeline Execution ---
if submitted and research_query:
    start_time = time.time()  # Start timing
    # Clean and normalize domains
    def clean_domain(domain):
        """Clean domain by removing protocol, www, and paths"""
        domain = domain.strip().lower()
        # Remove protocol if present
        if domain.startswith(('http://', 'https://')):
            domain = domain.split('://', 1)[1]
        # Remove www. if present
        if domain.startswith('www.'):
            domain = domain[4:]
        # Remove paths and query parameters
        domain = domain.split('/')[0]
        # Remove port if present
        domain = domain.split(':')[0]
        return domain
    
    # Process domains
    processed_include_domains = [clean_domain(d) for d in include_domains.split(",") if d.strip()]
    processed_exclude_domains = [clean_domain(d) for d in exclude_domains.split(",") if d.strip()]
    
    # Show processed domains to user
    if processed_include_domains:
        st.info(f"📋 Including domains: {', '.join(processed_include_domains)}")
    if processed_exclude_domains:
        st.info(f"🚫 Excluding domains: {', '.join(processed_exclude_domains)}")
    
    user_input = UserInput(
        research_query=research_query,
        reference_date=reference_date.strftime("%Y-%m-%d"),
        include_domains=processed_include_domains,
        exclude_domains=processed_exclude_domains,
        style_guidelines=style_guidelines,
        toc_guidelines=toc_guidelines,
        search_results_per_query=search_results_per_query,
        search_provider=search_provider
    )
    # Pass checklist state to report generation
    checklist = {
        "report": gen_report,
        "toc": gen_toc,
        "blog": gen_blog,
        "press_release": gen_press_release
    }
    with st.spinner("🔍 Generating search queries"):
        queries = generate_search_queries(user_input)

    st.success("✅ Generated Search Queries:")
    # If queries.queries is a JSON string:
    if isinstance(queries.queries, list) and len(queries.queries) == 1:
        try:
            queries_list = json.loads(queries.queries[0])
        except json.JSONDecodeError:
            queries_list = ast.literal_eval(queries.queries[0])
    else:
        queries_list = queries.queries
    st.code(queries_list)

    all_results = []
    with st.spinner("🌐 Fetching web results"):
       
        import concurrent.futures
        all_results_nested = []
        with concurrent.futures.ThreadPoolExecutor() as executor:
            futures = []
            for q in queries_list:
                st.write(f"Fetching results for query: {q}")
                # st.write("fvf",q)
                if user_input.search_provider == "exa":
                    futures.append(executor.submit(fetch_exa_results, q, user_input))
                else:  # parallel
                    futures.append(executor.submit(fetch_parallel_results, q, user_input))
            
            # Collect results and check for failures
            parallel_failures = 0
            for future in concurrent.futures.as_completed(futures):
                result = future.result()
                if not result and user_input.search_provider == "parallel":
                    parallel_failures += 1
                all_results_nested.append(result)
        
        # If Parallel AI failed for most queries, show warning and suggest fallback
        if user_input.search_provider == "parallel" and parallel_failures > len(queries_list) * 0.5:
            st.warning("⚠️ Parallel AI search is experiencing issues. This could be due to:")
            st.markdown("""
            - Missing or invalid API key (check your `.env` file)
            - API rate limits or service issues
            - Network connectivity problems
            
            **Recommendation**: Try switching to 'Exa' search provider in the sidebar for more reliable results.
            """)
        
        all_results = [item for sublist in all_results_nested for item in sublist]

    # --- Filter out low-value documents ---
    SEO_FARM_DOMAINS = set(DEFAULT_EXCLUDE_DOMAINS)
    
    # Combine SEO farm domains with user exclude domains
    all_excluded_domains = SEO_FARM_DOMAINS.copy()
    if processed_exclude_domains:
        all_excluded_domains.update([d.lower() for d in processed_exclude_domains])
    
    def is_low_value(doc):
        if not doc.content or len(doc.content.strip()) < MIN_CONTENT_LENGTH:
            return True
        if doc.source_domain.lower() in all_excluded_domains:
            return True
        # Optionally, filter out documents with no alphanumeric content
        if len(re.sub(r'[^a-zA-Z0-9]', '', doc.content)) < 50:
            return True
        return False
    filtered_results = [doc for doc in all_results if not is_low_value(doc)]
    st.info(f"🧹 Filtered to {len(filtered_results)} high-value documents")

    st.info(f"🔎 Retrieved {len(all_results)} total documents")

    # Display deduplicated URL count
    # deduped_urls = set()
    # for doc in all_results:
    #     if hasattr(doc, 'url') and doc.url:
    #         deduped_urls.add(doc.url)
    # st.info(f"🔗 Unique deduplicated URLs: {len(deduped_urls)}")

    # --- Display sources directly and compile URLs ---
    def compile_exa_results_txt(results):
        lines = []
        for idx, r in enumerate(results, 1):
            lines.append(f"Result {idx}")
            lines.append(f"Title: {r.title}")
            lines.append(f"URL: {r.url}")
            lines.append(f"Domain: {r.source_domain}")
            if hasattr(r, 'published_date') and r.published_date:
                lines.append(f"Published Date: {r.published_date}")
            lines.append(f"Search Query: {r.search_query}")
            lines.append("Content:")
            lines.append(r.content)
            lines.append("\n" + "-"*80 + "\n")
        return "\n".join(lines)
    
    def compile_urls_list(results):
        """Compile all unique URLs from search results"""
        urls = []
        seen_urls = set()
        for r in results:
            if r.url and r.url not in seen_urls:
                urls.append({
                    "title": r.title,
                    "url": r.url,
                    "domain": r.source_domain,
                    "search_query": r.search_query,
                    "published_date": getattr(r, 'published_date', None)
                })
                seen_urls.add(r.url)
        return urls

    if filtered_results:
        # Results are automatically saved to disk, no need for manual download button
        pass

    # --- Continue with relevance analysis ---
    with st.spinner("🧠 Analyzing relevance"):
        # Pool all documents together and analyze in one batch
        all_results_nested = asyncio.run(analyze_documents_in_batches(
            original_query=research_query,
            augmented_query=research_query,
            documents=filtered_results,
            exclude_domains=processed_exclude_domains
        ))
        relevance_results = all_results_nested

    # Count how many documents were filtered out due to exclude domains
    excluded_during_analysis = 0
    if processed_exclude_domains:
        for doc in filtered_results:
            if doc.source_domain.lower() in [d.lower() for d in processed_exclude_domains]:
                excluded_during_analysis += 1
    
    relevant_docs = [r for r in relevance_results if r.relevant_or_not]
    st.success(f"✅ {len(relevant_docs)} relevant documents found")
    
    if excluded_during_analysis > 0:
        st.info(f"🚫 {excluded_during_analysis} documents from excluded domains were skipped during relevance analysis")

    with st.spinner("📝 Generating final market report"):
        final_output = generate_final_report(
            summaries=relevant_docs,
            style_guidelines=style_guidelines,
            toc_guidelines=toc_guidelines,
            blog_style_guidelines=blog_style_guidelines,
            press_release_style_guidelines=press_release_style_guidelines,
            about_us=about_us,
            checklist=checklist
        )
    # st.write("DEBUG: final_output =", repr(final_output))
    end_time = time.time()  # End timing
    elapsed_time = end_time - start_time
    st.info(f"\u23F1 Total elapsed time: {elapsed_time:.2f} seconds")

    # --- Save outputs to disk ---

    # Sanitize user query for folder name
    def sanitize_filename(name):
        return re.sub(r'[^a-zA-Z0-9_\-]', '_', name)[:50]

    folder_name = sanitize_filename(research_query)
    os.makedirs(folder_name, exist_ok=True)

    # Save web search results (both raw and filtered)
    if all_results:
        # Save raw results (including excluded domains)
        exa_txt = compile_exa_results_txt(all_results)
        with open(os.path.join(folder_name, "web_search_results_raw.txt"), "w", encoding="utf-8") as f:
            f.write(exa_txt)
        
        # Save filtered results (excluding low-quality and excluded domains)
        if filtered_results:
            exa_txt_filtered = compile_exa_results_txt(filtered_results)
            with open(os.path.join(folder_name, "web_search_results_filtered.txt"), "w", encoding="utf-8") as f:
                f.write(exa_txt_filtered)
            
            # Save filtered sources as .txt file
            compiled_urls = compile_urls_list(filtered_results)
            sources_txt = "Sources Used in Research (After Filtering)\n" + "="*60 + "\n\n"
            sources_txt += f"Note: This list excludes low-quality domains and user-specified excluded domains.\n"
            sources_txt += f"Total sources after filtering: {len(filtered_results)}\n\n"
            for idx, source in enumerate(compiled_urls, 1):
                sources_txt += f"{idx}. {source['title']}\n"
                sources_txt += f"   URL: {source['url']}\n"
                sources_txt += f"   Domain: {source['domain']}\n"
                sources_txt += f"   Search Query: {source['search_query']}\n\n"
                if source.get('published_date'):
                    sources_txt += f"   Published Date: {source['published_date']}\n\n"
            
            with open(os.path.join(folder_name, "sources.txt"), "w", encoding="utf-8") as f:
                f.write(sources_txt)

    st.subheader("📄 Final Market Report")
    # Parse the output and display sections nicely
    try:
        parsed = json.loads(final_output)
        # Accept both 'report' and 'report_description' as valid keys
        report = parsed.get("report") or parsed.get("report_description")
        blog = parsed.get("blog")
        press_release = parsed.get("press_release")
        toc = parsed.get("toc")
        model_usage = parsed.get("model_usage_summary")

        if toc:
            st.markdown("### Table of Contents")
            st.code(toc, language="markdown")
        else:
            st.info("No Table of Contents generated.")

        if report:
            st.markdown("### Report Description")
            st.code(report, language="markdown")
        else:
            st.info("No Report Description generated.")

        if blog:
            st.markdown("### Blog Post")
            st.code(blog, language="markdown")
        else:
            st.info("No Blog Post generated.")

        if press_release:
            st.markdown("### Press Release")
            st.code(press_release, language="markdown")
        else:
            st.info("No Press Release generated.")

        if model_usage:
            st.markdown("---\n#### Model Usage Summary")
            st.json(model_usage)
            
            # Save model usage summary as JSON file
            model_usage_json = json.dumps(model_usage, indent=2)
            with open(os.path.join(folder_name, "model_usage_summary.json"), "w", encoding="utf-8") as f:
                f.write(model_usage_json)
        
        # --- PDF Download Section ---
        st.markdown("---")
        st.subheader("📄 Download Report as PDF")
        
        try:
            # Generate PDF without model summary
            # Create a copy of the parsed data without model_usage_summary
            pdf_data = parsed.copy()
            if 'model_usage_summary' in pdf_data:
                del pdf_data['model_usage_summary']
            
            # Convert back to JSON for Word document generation
            word_json = json.dumps(pdf_data)
            word_bytes, filename = create_word_download(word_json, research_query)
            
            # Save Word document to folder
            word_filename = f"market_research_report_{sanitize_filename(research_query)}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.docx"
            with open(os.path.join(folder_name, word_filename), "wb") as f:
                f.write(word_bytes)
            
            st.success("✅ Word document report generated successfully and saved to the output folder!")
            
        except Exception as e:
            st.error(f"❌ Error generating Word document: {str(e)}")
            st.info("You can still download the report content as JSON below.")
        
        # Show success message about saved files
        st.success(f"📁 All files have been saved to the '{folder_name}' folder:")
        st.info(f"• web_search_results_raw.txt - Raw web search results (including excluded domains)\n• web_search_results_filtered.txt - Filtered web search results (excluding low-quality and excluded domains)\n• sources.txt - List of filtered sources used in research\n• market_research_report_*.docx - Word document report (without model summary)\n• model_usage_summary.json - Model usage statistics (if available)")
        
        
    except Exception as e:
        st.code(final_output, language="json")
        st.error(f"Could not parse or display the report sections: {e}")
        
        # Save raw output as JSON file even if parsing failed
        with open(os.path.join(folder_name, "raw_report_output.json"), "w", encoding="utf-8") as f:
            f.write(final_output)
        
        # Still try to generate Word document even if parsing failed
        try:
            word_bytes, filename = create_word_download(final_output, research_query)
            
            # Save Word document to folder even if parsing failed
            word_filename = f"market_research_report_{sanitize_filename(research_query)}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.docx"
            with open(os.path.join(folder_name, word_filename), "wb") as f:
                f.write(word_bytes)
            
            st.success("✅ Word document report generated successfully and saved to the output folder!")
        except Exception as word_error:
            st.error(f"❌ Error generating Word document: {str(word_error)}")
        
        # Show success message about saved files (even if parsing failed)
        st.success(f"📁 Files have been saved to the '{folder_name}' folder:")
        st.info(f"• web_search_results_raw.txt - Raw web search results (including excluded domains)\n• web_search_results_filtered.txt - Filtered web search results (excluding low-quality and excluded domains)\n• sources.txt - List of filtered sources used in research\n• raw_report_output.json - Raw report output\n• market_research_report_*.docx - Word document report (if generated)")
    
    # --- Present compiled URLs at the end ---
    if filtered_results:
        st.markdown("---")
        st.subheader("🔗 Sources Used in Research (After Filtering)")
        
        # Compile filtered URLs
        compiled_urls = compile_urls_list(filtered_results)
        
        st.info(f"📊 Total unique sources after filtering: {len(compiled_urls)}")
        
        # Display URLs in a nice format
        with st.expander("📋 Complete Source List", expanded=True):
            for idx, source in enumerate(compiled_urls, 1):
                col1, col2 = st.columns([3, 1])
                with col1:
                    st.markdown(f"**{idx}. {source['title']}**")
                    st.markdown(f"🔗 {source['url']}")
                with col2:
                    st.markdown(f"🌐 {source['domain']}")
                    st.markdown(f"🔍 {source['search_query']}")
                st.markdown("---")
        
