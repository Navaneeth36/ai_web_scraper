"""
main.py
~~~~~~~
Streamlit web interface for AI Web Scraper.
Orchestrates: input → scrape → AI extract → display.
Includes error handling, spinners, and debug view.
"""

import streamlit as st
from scrape import scrape_website
from ai_extract import extract_with_ai

# --- Page config: title, layout, icon ---
st.set_page_config(
    page_title="AI Web Scraper",
    page_icon="robot",
    layout="centered"
)

# --- Header ---
st.title("AI Web Scraper")
st.markdown("**Selenium + Local AI (Llama 3.2:1b)** • Extracts product data from any site")

# --- Input ---
url = st.text_input(
    "Enter Website URL",
    placeholder="https://example.com/product"
)

# --- Main action ---
if st.button("Scrape & Extract with AI", type="primary"):
    if not url.startswith(("http://", "https://")):
        st.error("Please enter a valid URL (include http:// or https://)")
    else:
        # --- Step 1: Scrape ---
        with st.spinner("Launching headless browser..."):
            result = scrape_website(url)

        if "error" in result:
            st.error(f"Scraping failed: {result['error']}")
        else:
            st.success(f"**Page Title:** {result['title']}")

            # --- Step 2: AI Extraction ---
            with st.spinner("Running local AI (Llama 3.2:1b)..."):
                ai_result = extract_with_ai(result["html"], url)

            # --- Display AI Output ---
            if "error" in ai_result:
                st.warning("AI extraction failed. Showing raw response:")
                st.json(ai_result)
            else:
                st.success("AI Extraction Complete!")
                st.json(ai_result, expanded=True)

            # --- Debug: Raw HTML ---
            with st.expander("View Raw HTML (Debug)"):
                st.text_area("HTML Preview", result["html"][:3000], height=150)