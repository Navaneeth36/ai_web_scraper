"""
scrape.py
~~~~~~~~~
Headless Chrome scraper using Selenium + webdriver-manager.
Handles JavaScript-rendered pages (React, SPA, etc.).
Returns structured dict with title + full HTML.
"""

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup
import time

def scrape_website(url: str) -> dict:
    """
    Scrape a URL and return parsed data.
    Uses headless Chrome – no browser window appears.
    """
    print(f"[SCRAPER] Launching headless Chrome for: {url}")

    # --- Chrome options: headless, stable, realistic ---
    options = Options()
    options.add_argument("--headless")                    # Run without GUI
    options.add_argument("--no-sandbox")                  # Required on some systems
    options.add_argument("--disable-dev-shm-usage")       # Prevent memory issues
    options.add_argument("--disable-gpu")                 # No GPU needed
    options.add_argument("--window-size=1920,1080")       # Standard viewport
    options.add_argument(
        "--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36"
    )  # Avoid bot detection

    # --- Auto-download & manage ChromeDriver ---
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=options)

    try:
        driver.get(url)
        time.sleep(3)  # Wait for JS to execute (React, lazy-load, etc.)

        html = driver.page_source
        soup = BeautifulSoup(html, 'html.parser')
        title = soup.find('title').get_text(strip=True) if soup.find('title') else "Untitled"

        print(f"[SCRAPER] Success – Title: {title[:60]}...")
        return {
            "url": url,
            "title": title,
            "html": html,
            "soup": soup
        }

    except Exception as e:
        print(f"[SCRAPER] Failed: {e}")
        return {"error": f"Scraping failed: {str(e)}"}
    finally:
        driver.quit()  # Always close browser – avoid memory leaks