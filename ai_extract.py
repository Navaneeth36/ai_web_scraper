"""
ai_extract.py – FIXED FOR REAL DATA EXTRACTION
Forces LLM to analyze HTML, not repeat prompt.
"""

from langchain_ollama import OllamaLLM
import json
import re

llm = OllamaLLM(model="llama3.2:1b", temperature=0.3)  # Slight increase for reasoning

def extract_with_ai(html: str, url: str) -> dict:
    prompt = f"""
You are a web scraping expert. Analyze the HTML below and extract ONLY real data.

Return ONLY valid JSON. No explanations. No repeating instructions.

{{
  "product_name": "extract actual product or page title",
  "price": "find price with currency, e.g. £229.00 or null",
  "description": "write 1-2 sentence product summary"
}}

URL: {url}
HTML:
{html[:4000]}
"""

    try:
        response = llm.invoke(prompt)

        # Remove code blocks
        cleaned = re.sub(r'```json|```', '', response, flags=re.IGNORECASE).strip()

        # Find JSON block
        match = re.search(r'\{.*\}', cleaned, re.DOTALL)
        if not match:
            return {"error": "No JSON found", "raw": cleaned[:500]}

        data = json.loads(match.group())

        # FINAL VALIDATION: Reject if it looks like prompt
        if any(phrase in str(data).lower() for phrase in [
            "main product", "with currency", "1-2 sentence", "extract actual"
        ]):
            return {"error": "AI repeated prompt", "raw": cleaned[:500]}

        return data

    except Exception as e:
        return {"error": f"Parse failed: {e}", "raw": cleaned[:500]}