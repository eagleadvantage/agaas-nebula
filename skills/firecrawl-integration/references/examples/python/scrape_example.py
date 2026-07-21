"""
Example: Scrape a page and extract content

Requirements:
- pip install firecrawl-py
- FIRECRAWL_API_KEY in .env
"""

import os
import json
from pathlib import Path
from firecrawl import FirecrawlApp

# Initialize app
app = FirecrawlApp(api_key=os.getenv("FIRECRAWL_API_KEY"))

# Create output dir
Path(".firecrawl").mkdir(exist_ok=True)


def scrape_article(url: str) -> dict:
    """Scrape an article and return markdown."""
    print(f"Scraping: {url}")

    result = app.scrape_url(
        url,
        params={
            "formats": ["markdown"],
            "onlyMainContent": True,
        },
    )

    return {
        "url": result.get("url"),
        "markdown": result.get("markdown"),
        "metadata": result.get("metadata", {}),
    }


def scrape_with_links(url: str) -> dict:
    """Scrape a page and extract both content and links."""
    result = app.scrape_url(
        url,
        params={
            "formats": ["markdown", "links"],
            "onlyMainContent": True,
        },
    )

    return {
        "content": result.get("markdown"),
        "links": result.get("links", []),
    }


def ask_about_page(url: str, question: str) -> str:
    """Ask a question about a page (costs 5 credits)."""
    result = app.scrape_url(
        url,
        params={
            "formats": ["markdown"],
            "query": question,
        },
    )

    return result.get("answer", "No answer found")


def main():
    try:
        # Example 1: Scrape article
        print("\n=== Example 1: Scrape Article ===")
        article = scrape_article("https://example.com/blog/ai-trends-2026")
        print(f"Title: {article['metadata'].get('title')}")
        print(f"Content length: {len(article['markdown'] or '')} chars")

        with open(".firecrawl/article.md", "w") as f:
            f.write(article["markdown"] or "")

        # Example 2: Scrape with links
        print("\n=== Example 2: Scrape + Links ===")
        doc_with_links = scrape_with_links("https://docs.example.com/api")
        print(f"Found {len(doc_with_links['links'])} links")

        with open(".firecrawl/page-links.json", "w") as f:
            json.dump(doc_with_links["links"], f, indent=2)

        # Example 3: Ask a question
        print("\n=== Example 3: Ask About Page ===")
        price = ask_about_page(
            "https://example.com/pricing",
            "What is the enterprise plan price?",
        )
        print(f"Answer: {price}")

        print("\n✓ All examples completed!")

    except Exception as e:
        print(f"Error: {e}")
        exit(1)


if __name__ == "__main__":
    main()
