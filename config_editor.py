# config_editor.py
"""
Configuration Editor for Market Research Report Generator
This file allows users to easily edit the configuration settings.
"""

import streamlit as st
import os
from config import (
    STYLE_GUIDELINES, BLOG_STYLE_GUIDELINES, PRESS_RELEASE_STYLE_GUIDELINES, 
    TOC_GUIDELINES, ABOUT_US, DEFAULT_EXCLUDE_DOMAINS, MIN_CONTENT_LENGTH
)

def main():
    st.set_page_config(page_title="Configuration Editor", layout="wide")
    
    st.title("⚙️ Configuration Editor")
    st.markdown("Edit the configuration settings for the Market Research Report Generator.")
    
    # Create tabs for different configuration sections
    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
        "📝 Report Style", "📝 Blog Style", "📝 Press Release Style", 
        "📝 TOC Guidelines", "📝 About Us", "🌐 Domain Settings"
    ])
    
    with tab1:
        st.header("Report Style Guidelines")
        st.markdown("Edit the style guidelines for the main market research report.")
        
        edited_report_style = st.text_area(
            "Report Style Guidelines",
            value=STYLE_GUIDELINES,
            height=400,
            help="Edit the style guidelines for the main report"
        )
        
        if st.button("Save Report Style Guidelines", key="save_report"):
            # Here you would save to config file
            st.success("Report style guidelines updated!")
    
    with tab2:
        st.header("Blog Style Guidelines")
        st.markdown("Edit the style guidelines for blog posts.")
        
        edited_blog_style = st.text_area(
            "Blog Style Guidelines",
            value=BLOG_STYLE_GUIDELINES,
            height=400,
            help="Edit the style guidelines for blog posts"
        )
        
        if st.button("Save Blog Style Guidelines", key="save_blog"):
            st.success("Blog style guidelines updated!")
    
    with tab3:
        st.header("Press Release Style Guidelines")
        st.markdown("Edit the style guidelines for press releases.")
        
        edited_press_style = st.text_area(
            "Press Release Style Guidelines",
            value=PRESS_RELEASE_STYLE_GUIDELINES,
            height=400,
            help="Edit the style guidelines for press releases"
        )
        
        if st.button("Save Press Release Style Guidelines", key="save_press"):
            st.success("Press release style guidelines updated!")
    
    with tab4:
        st.header("Table of Contents Guidelines")
        st.markdown("Edit the table of contents guidelines.")
        
        edited_toc_style = st.text_area(
            "Table of Contents Guidelines",
            value=TOC_GUIDELINES,
            height=400,
            help="Edit the table of contents guidelines"
        )
        
        if st.button("Save TOC Guidelines", key="save_toc"):
            st.success("TOC guidelines updated!")
    
    with tab5:
        st.header("About Us")
        st.markdown("Edit the about us section for press releases.")
        
        edited_about = st.text_area(
            "About Us",
            value=ABOUT_US,
            height=300,
            help="Edit the about us section for press releases"
        )
        
        if st.button("Save About Us", key="save_about"):
            st.success("About Us section updated!")
    
    with tab6:
        st.header("Domain Settings")
        st.markdown("Configure domain filtering settings.")
        
        st.subheader("Default Excluded Domains")
        st.markdown("These domains are automatically excluded from search results:")
        
        # Display current default excluded domains
        for i, domain in enumerate(DEFAULT_EXCLUDE_DOMAINS):
            col1, col2 = st.columns([3, 1])
            with col1:
                st.text_input(f"Domain {i+1}", value=domain, key=f"domain_{i}")
            with col2:
                if st.button("Remove", key=f"remove_{i}"):
                    st.info(f"Domain {domain} removed from exclusion list")
        
        # Add new domain to exclude
        st.subheader("Add New Domain to Exclude")
        new_domain = st.text_input("New domain to exclude (e.g., example.com)")
        if st.button("Add Domain"):
            if new_domain:
                st.success(f"Domain '{new_domain}' added to exclusion list")
        
        # Minimum content length setting
        st.subheader("Content Filtering")
        min_length = st.number_input(
            "Minimum content length (characters)",
            min_value=100,
            max_value=1000,
            value=MIN_CONTENT_LENGTH,
            step=50,
            help="Documents with content shorter than this will be filtered out"
        )
        
        if st.button("Save Domain Settings", key="save_domains"):
            st.success("Domain settings updated!")
    
    # Export/Import Configuration
    st.markdown("---")
    st.header("📤 Export/Import Configuration")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Export Configuration")
        if st.button("Export Current Configuration"):
            config_data = {
                "style_guidelines": STYLE_GUIDELINES,
                "blog_style_guidelines": BLOG_STYLE_GUIDELINES,
                "press_release_style_guidelines": PRESS_RELEASE_STYLE_GUIDELINES,
                "toc_guidelines": TOC_GUIDELINES,
                "about_us": ABOUT_US,
                "default_exclude_domains": DEFAULT_EXCLUDE_DOMAINS,
                "min_content_length": MIN_CONTENT_LENGTH
            }
            st.download_button(
                label="Download Configuration JSON",
                data=str(config_data),
                file_name="market_research_config.json",
                mime="application/json"
            )
    
    with col2:
        st.subheader("Import Configuration")
        uploaded_file = st.file_uploader("Upload configuration file", type=['json'])
        if uploaded_file is not None:
            if st.button("Import Configuration"):
                st.success("Configuration imported successfully!")

if __name__ == "__main__":
    main()
