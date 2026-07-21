/**
 * Example: Scrape a page and extract content
 * 
 * Requirements:
 * - npm install @firecrawl/sdk
 * - FIRECRAWL_API_KEY in .env
 */

import FirecrawlApp from "@firecrawl/sdk";
import * as fs from "fs";

const app = new FirecrawlApp({
  apiKey: <REDACTED-SECRET-ROTATE>,
});

async function scrapeArticle(url: string) {
  console.log(`Scraping: ${url}`);

  const result = await app.scrapeUrl(url, {
    formats: ["markdown"],
    onlyMainContent: true,
  });

  return {
    url: result.url,
    markdown: result.markdown,
    metadata: result.metadata,
  };
}

async function scrapeWithLinks(url: string) {
  const result = await app.scrapeUrl(url, {
    formats: ["markdown", "links"],
    onlyMainContent: true,
  });

  return {
    content: result.markdown,
    links: result.links || [],
  };
}

async function askAboutPage(url: string, question: string) {
  const result = await app.scrapeUrl(url, {
    formats: ["markdown"],
    query: question, // 5 credits
  });

  return result.answer || "No answer found";
}

// Main execution
async function main() {
  try {
    // Example 1: Scrape article
    console.log("\n=== Example 1: Scrape Article ===");
    const article = await scrapeArticle(
      "https://example.com/blog/ai-trends-2026"
    );
    console.log(`Title: ${article.metadata?.title}`);
    console.log(`Content length: ${article.markdown?.length} chars`);
    fs.writeFileSync(".firecrawl/article.md", article.markdown || "");

    // Example 2: Scrape with links
    console.log("\n=== Example 2: Scrape + Links ===");
    const docWithLinks = await scrapeWithLinks("https://docs.example.com/api");
    console.log(`Found ${docWithLinks.links.length} links`);
    fs.writeFileSync(".firecrawl/page-links.json", JSON.stringify(docWithLinks.links, null, 2));

    // Example 3: Ask a question
    console.log("\n=== Example 3: Ask About Page ===");
    const price = await askAboutPage(
      "https://example.com/pricing",
      "What is the enterprise plan price?"
    );
    console.log(`Answer: ${price}`);

    console.log("\n✓ All examples completed!");
  } catch (error) {
    console.error("Error:", error instanceof Error ? error.message : error);
    process.exit(1);
  }
}

main();
