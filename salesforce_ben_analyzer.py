#!/usr/bin/env python3
"""
Salesforce Ben Author Content Analyzer

This script analyzes Salesforce Ben author profiles to extract:
- Author name
- Total article count
- Whether they write Salesforce-related content
- Verification notes

Usage:
    python salesforce_ben_analyzer.py input.json output.csv

Requirements:
    pip install requests beautifulsoup4 lxml
"""

import json
import csv
import time
import random
import re
import argparse
import sys
from dataclasses import dataclass, field
from typing import Optional, List, Tuple
from urllib.parse import urljoin, urlparse
from datetime import datetime

try:
    import requests
    from bs4 import BeautifulSoup
except ImportError:
    print("Error: Required packages not installed.")
    print("Run: pip install requests beautifulsoup4 lxml")
    sys.exit(1)


# =============================================================================
# CONFIGURATION
# =============================================================================

# Request settings
REQUEST_TIMEOUT = 15
MAX_RETRIES = 3
RETRY_DELAY_BASE = 2  # Exponential backoff base (2s, 4s, 8s)
REQUEST_DELAY_MIN = 1.0  # Min delay between requests
REQUEST_DELAY_MAX = 3.0  # Max delay between requests

# User agents to rotate
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Safari/605.1.15",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
]

# Salesforce-related keywords for content classification
SALESFORCE_KEYWORDS = [
    # Core platform
    "salesforce", "sfdc", "force.com", "lightning", "classic",
    # Development
    "apex", "visualforce", "lwc", "lightning web component", "aura",
    "soql", "sosl", "trigger", "batch apex", "flow",
    # Admin topics
    "admin", "administrator", "sandbox", "deployment", "change set",
    "permission set", "profile", "role hierarchy", "sharing rule",
    "validation rule", "workflow", "process builder",
    # Clouds and products
    "sales cloud", "service cloud", "marketing cloud", "commerce cloud",
    "experience cloud", "community cloud", "health cloud", "financial services cloud",
    "pardot", "account engagement", "einstein", "tableau crm",
    "mulesoft", "slack", "heroku", "data cloud",
    # Features
    "appexchange", "trailhead", "dreamforce", "release",
    "spring release", "summer release", "winter release",
    "cpq", "billing", "field service", "omnichannel",
    # Certifications
    "certified", "certification", "platform developer", "platform app builder",
    "sales cloud consultant", "service cloud consultant",
    # Integration
    "salesforce connect", "external object", "api", "rest api", "soap api",
    "bulk api", "streaming api", "metadata api",
]

# Non-Salesforce keywords that indicate different content
NON_SALESFORCE_KEYWORDS = [
    "microsoft dynamics", "hubspot", "zoho", "pipedrive", "freshsales",
    "aws", "azure", "gcp", "kubernetes", "docker",
    "leadership advice", "management tips", "career coaching",
    "general business", "life lessons",
]


# =============================================================================
# DATA CLASSES
# =============================================================================

@dataclass
class ArticleSample:
    """Represents a sampled article for content analysis."""
    title: str
    url: str
    description: Optional[str] = None
    is_salesforce_content: Optional[bool] = None
    keywords_found: List[str] = field(default_factory=list)


@dataclass
class AuthorResult:
    """Result of analyzing a single author."""
    author_name: str
    salesforce_content: str  # YES, NO, MIXED, UNCLEAR
    article_count: str  # Number or status string
    verification_notes: str
    error_flag: str  # NONE or specific error code
    url: str
    sampled_articles: List[ArticleSample] = field(default_factory=list)


# =============================================================================
# HTTP CLIENT
# =============================================================================

class HttpClient:
    """HTTP client with retry logic, rate limiting, and user-agent rotation."""

    def __init__(self):
        self.session = requests.Session()
        self.request_count = 0

    def get_headers(self) -> dict:
        """Get request headers with rotated user agent."""
        return {
            "User-Agent": random.choice(USER_AGENTS),
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.5",
            "Accept-Encoding": "gzip, deflate, br",
            "Connection": "keep-alive",
            "Upgrade-Insecure-Requests": "1",
            "Sec-Fetch-Dest": "document",
            "Sec-Fetch-Mode": "navigate",
            "Sec-Fetch-Site": "none",
            "Sec-Fetch-User": "?1",
            "Cache-Control": "max-age=0",
        }

    def fetch(self, url: str, retry_count: int = 0) -> Tuple[Optional[str], Optional[str]]:
        """
        Fetch a URL with retry logic.

        Returns:
            Tuple of (html_content, error_message)
        """
        # Rate limiting
        if self.request_count > 0:
            delay = random.uniform(REQUEST_DELAY_MIN, REQUEST_DELAY_MAX)
            time.sleep(delay)

        self.request_count += 1

        try:
            response = self.session.get(
                url,
                headers=self.get_headers(),
                timeout=REQUEST_TIMEOUT,
                allow_redirects=True
            )

            if response.status_code == 200:
                return response.text, None
            elif response.status_code == 403:
                return None, "ACCESS_FORBIDDEN"
            elif response.status_code == 404:
                return None, "PAGE_NOT_FOUND"
            elif response.status_code >= 500:
                if retry_count < MAX_RETRIES:
                    time.sleep(RETRY_DELAY_BASE ** (retry_count + 1))
                    return self.fetch(url, retry_count + 1)
                return None, f"SERVER_ERROR_{response.status_code}"
            else:
                return None, f"HTTP_{response.status_code}"

        except requests.exceptions.Timeout:
            if retry_count < MAX_RETRIES:
                time.sleep(RETRY_DELAY_BASE ** (retry_count + 1))
                return self.fetch(url, retry_count + 1)
            return None, "TIMEOUT"
        except requests.exceptions.ConnectionError:
            if retry_count < MAX_RETRIES:
                time.sleep(RETRY_DELAY_BASE ** (retry_count + 1))
                return self.fetch(url, retry_count + 1)
            return None, "CONNECTION_ERROR"
        except Exception as e:
            return None, f"ERROR: {str(e)[:50]}"


# =============================================================================
# CONTENT ANALYZER
# =============================================================================

class ContentAnalyzer:
    """Analyzes content to determine if it's Salesforce-related."""

    @staticmethod
    def extract_text(soup: BeautifulSoup) -> str:
        """Extract readable text from HTML."""
        # Remove script and style elements
        for element in soup(["script", "style", "nav", "footer", "header"]):
            element.decompose()

        text = soup.get_text(separator=" ", strip=True)
        return text.lower()

    @staticmethod
    def find_salesforce_keywords(text: str) -> List[str]:
        """Find Salesforce keywords in text."""
        text_lower = text.lower()
        found = []
        for keyword in SALESFORCE_KEYWORDS:
            if keyword.lower() in text_lower:
                found.append(keyword)
        return found

    @staticmethod
    def find_non_salesforce_keywords(text: str) -> List[str]:
        """Find non-Salesforce keywords in text."""
        text_lower = text.lower()
        found = []
        for keyword in NON_SALESFORCE_KEYWORDS:
            if keyword.lower() in text_lower:
                found.append(keyword)
        return found

    @classmethod
    def is_salesforce_content(cls, text: str) -> Tuple[bool, List[str]]:
        """
        Determine if content is Salesforce-related.

        Returns:
            Tuple of (is_salesforce, keywords_found)
        """
        sf_keywords = cls.find_salesforce_keywords(text)
        non_sf_keywords = cls.find_non_salesforce_keywords(text)

        # Strong indicators of Salesforce content
        if len(sf_keywords) >= 3:
            return True, sf_keywords

        # If more non-SF keywords than SF keywords, likely not SF content
        if len(non_sf_keywords) > len(sf_keywords) and len(sf_keywords) < 2:
            return False, sf_keywords

        # Weak Salesforce signals
        if len(sf_keywords) >= 1:
            return True, sf_keywords

        return False, sf_keywords


# =============================================================================
# AUTHOR PAGE PARSER
# =============================================================================

class AuthorPageParser:
    """Parses Salesforce Ben author pages."""

    def __init__(self, http_client: HttpClient):
        self.http = http_client
        self.analyzer = ContentAnalyzer()

    def extract_author_name_from_url(self, url: str) -> str:
        """Extract author name from URL path."""
        # URL format: /author/firstname-lastname/
        path = urlparse(url).path
        match = re.search(r'/author/([^/]+)/?', path)
        if match:
            slug = match.group(1)
            # Convert slug to name
            name = slug.replace('-', ' ').title()
            return name
        return "NAME_NOT_FOUND"

    def extract_author_name(self, soup: BeautifulSoup, url: str) -> str:
        """Extract author name from page."""
        # Try various selectors for author name
        selectors = [
            "h1.author-name",
            "h1.entry-title",
            ".author-title h1",
            ".author-header h1",
            "h1",
            ".author-bio h2",
            "article header h1",
        ]

        for selector in selectors:
            element = soup.select_one(selector)
            if element:
                name = element.get_text(strip=True)
                # Clean up common prefixes
                for prefix in ["About ", "Posts by ", "Articles by ", "Author: "]:
                    if name.startswith(prefix):
                        name = name[len(prefix):]
                if name and len(name) > 2 and len(name) < 100:
                    return name

        # Fallback to URL extraction
        return self.extract_author_name_from_url(url)

    def extract_article_count(self, soup: BeautifulSoup) -> Tuple[str, str]:
        """
        Extract article count from page.

        Returns:
            Tuple of (count_string, method_used)
        """
        # Look for explicit count in text
        page_text = soup.get_text()

        # Pattern: "Showing X articles" or "X articles" or "X posts"
        patterns = [
            r'showing\s+(\d+)\s+(?:of\s+)?(\d+)?\s*(?:articles?|posts?)',
            r'(\d+)\s+(?:articles?|posts?)\s+(?:by|from)',
            r'page\s+\d+\s+of\s+(\d+)',
            r'(\d+)\s+results?',
        ]

        for pattern in patterns:
            match = re.search(pattern, page_text.lower())
            if match:
                count = match.group(2) if match.lastindex >= 2 and match.group(2) else match.group(1)
                return count, f"Extracted from text pattern: {pattern[:30]}"

        # Count article elements on page
        article_selectors = [
            "article.post",
            ".post-item",
            ".article-item",
            ".entry",
            ".blog-post",
            "article",
            ".post",
            ".latest-posts article",
            ".author-posts article",
        ]

        for selector in article_selectors:
            articles = soup.select(selector)
            if articles and len(articles) > 0:
                count = len(articles)

                # Check for pagination
                pagination = soup.select_one(".pagination, .nav-links, .page-numbers")
                if pagination:
                    # Try to find total pages
                    page_links = pagination.select("a")
                    max_page = 1
                    for link in page_links:
                        text = link.get_text(strip=True)
                        if text.isdigit():
                            max_page = max(max_page, int(text))

                    if max_page > 1:
                        estimated_total = count * max_page
                        return str(estimated_total), f"Estimated from {count} articles × {max_page} pages"

                return str(count), f"Counted {count} article elements on page"

        return "0", "No articles section found"

    def extract_article_links(self, soup: BeautifulSoup, base_url: str) -> List[Tuple[str, str]]:
        """
        Extract article links from author page.

        Returns:
            List of (title, url) tuples
        """
        articles = []

        # Try various selectors
        selectors = [
            ("article.post h2 a", "article.post"),
            (".post-item h2 a", ".post-item"),
            (".entry-title a", ".entry"),
            ("article h2 a", "article"),
            ("article h3 a", "article"),
            (".post h2 a", ".post"),
            ("h2.entry-title a", None),
            ("a.post-title", None),
        ]

        for link_selector, container_selector in selectors:
            links = soup.select(link_selector)
            if links:
                for link in links:
                    title = link.get_text(strip=True)
                    href = link.get("href", "")
                    if href and title:
                        full_url = urljoin(base_url, href)
                        articles.append((title, full_url))
                if articles:
                    break

        return articles

    def sample_article(self, url: str, title: str) -> ArticleSample:
        """Fetch and analyze a single article."""
        sample = ArticleSample(title=title, url=url)

        html, error = self.http.fetch(url)
        if error:
            sample.is_salesforce_content = None
            return sample

        soup = BeautifulSoup(html, "lxml")

        # Get article content
        content_selectors = [
            "article .entry-content",
            ".post-content",
            "article .content",
            ".article-body",
            "article",
            ".entry-content",
        ]

        content_text = ""
        for selector in content_selectors:
            content = soup.select_one(selector)
            if content:
                content_text = self.analyzer.extract_text(content)
                break

        if not content_text:
            content_text = self.analyzer.extract_text(soup)

        # Add title to analysis
        full_text = f"{title} {content_text}"

        is_sf, keywords = self.analyzer.is_salesforce_content(full_text)
        sample.is_salesforce_content = is_sf
        sample.keywords_found = keywords[:10]  # Limit keywords stored

        # Try to get description
        meta_desc = soup.select_one('meta[name="description"]')
        if meta_desc:
            sample.description = meta_desc.get("content", "")[:200]

        return sample

    def analyze_author(self, url: str) -> AuthorResult:
        """Analyze a single author page."""
        result = AuthorResult(
            author_name="",
            salesforce_content="UNCLEAR",
            article_count="N/A",
            verification_notes="",
            error_flag="NONE",
            url=url
        )

        # Fetch author page
        html, error = self.http.fetch(url)

        if error:
            result.author_name = self.extract_author_name_from_url(url)
            result.error_flag = error
            result.verification_notes = f"Failed to access page: {error}"
            return result

        soup = BeautifulSoup(html, "lxml")

        # Extract author name
        result.author_name = self.extract_author_name(soup, url)

        # Extract article count
        count, count_method = self.extract_article_count(soup)
        result.article_count = count

        # Get article links
        article_links = self.extract_article_links(soup, url)

        if not article_links:
            result.salesforce_content = "UNCLEAR"
            result.verification_notes = f"Article count: {count} ({count_method}). No article links found to sample."
            if count == "0":
                result.error_flag = "NO_CONTENT_SECTION_FOUND"
            return result

        # Sample articles (first and middle if 10+, otherwise first 2)
        articles_to_sample = []
        if len(article_links) >= 10:
            articles_to_sample = [article_links[0], article_links[len(article_links) // 2]]
        elif len(article_links) >= 2:
            articles_to_sample = article_links[:2]
        else:
            articles_to_sample = article_links[:1]

        # Analyze sampled articles
        sf_count = 0
        non_sf_count = 0
        sampled_titles = []
        all_keywords = []

        for title, article_url in articles_to_sample:
            sample = self.sample_article(article_url, title)
            result.sampled_articles.append(sample)
            sampled_titles.append(title)

            if sample.is_salesforce_content is True:
                sf_count += 1
                all_keywords.extend(sample.keywords_found)
            elif sample.is_salesforce_content is False:
                non_sf_count += 1

        # Determine content classification
        total_sampled = sf_count + non_sf_count

        if total_sampled == 0:
            result.salesforce_content = "UNCLEAR"
            result.verification_notes = f"Sampled {len(articles_to_sample)} articles but could not analyze content"
        elif sf_count == total_sampled:
            result.salesforce_content = "YES"
            unique_keywords = list(set(all_keywords))[:5]
            result.verification_notes = (
                f"Sampled {total_sampled} articles; all Salesforce-related. "
                f"Keywords: {', '.join(unique_keywords)}. "
                f"Articles: {'; '.join(sampled_titles[:2])}"
            )
        elif non_sf_count == total_sampled:
            result.salesforce_content = "NO"
            result.verification_notes = (
                f"Sampled {total_sampled} articles; none Salesforce-related. "
                f"Articles: {'; '.join(sampled_titles[:2])}"
            )
        else:
            result.salesforce_content = "MIXED"
            pct_sf = int((sf_count / total_sampled) * 100)
            result.verification_notes = (
                f"Sampled {total_sampled} articles; {pct_sf}% Salesforce-related. "
                f"Articles: {'; '.join(sampled_titles[:2])}"
            )

        # Add count method to notes
        result.verification_notes += f". Count method: {count_method}"

        return result


# =============================================================================
# BATCH PROCESSOR
# =============================================================================

class BatchProcessor:
    """Processes a batch of author URLs."""

    def __init__(self):
        self.http = HttpClient()
        self.parser = AuthorPageParser(self.http)
        self.results: List[AuthorResult] = []

    def process_batch(self, urls: List[dict], progress_callback=None) -> List[AuthorResult]:
        """Process a batch of author URLs."""
        self.results = []
        total = len(urls)

        for i, item in enumerate(urls):
            url = item.get("salesforce_ben_url", "")
            batch_index = item.get("batch_index", i + 1)

            if progress_callback:
                progress_callback(i + 1, total, url)

            print(f"[{i+1}/{total}] Processing: {url}")

            try:
                result = self.parser.analyze_author(url)
                self.results.append(result)

                # Print quick result
                print(f"         → {result.author_name}: {result.salesforce_content} "
                      f"({result.article_count} articles) [{result.error_flag}]")

            except Exception as e:
                # Create error result
                result = AuthorResult(
                    author_name=self.parser.extract_author_name_from_url(url),
                    salesforce_content="UNCLEAR",
                    article_count="N/A",
                    verification_notes=f"Processing error: {str(e)[:100]}",
                    error_flag="PROCESSING_ERROR",
                    url=url
                )
                self.results.append(result)
                print(f"         → ERROR: {str(e)[:50]}")

        return self.results

    def get_summary_stats(self) -> dict:
        """Generate summary statistics."""
        total = len(self.results)

        stats = {
            "total_processed": total,
            "yes_count": sum(1 for r in self.results if r.salesforce_content == "YES"),
            "no_count": sum(1 for r in self.results if r.salesforce_content == "NO"),
            "mixed_count": sum(1 for r in self.results if r.salesforce_content == "MIXED"),
            "unclear_count": sum(1 for r in self.results if r.salesforce_content == "UNCLEAR"),
            "error_count": sum(1 for r in self.results if r.error_flag != "NONE"),
            "page_not_found": sum(1 for r in self.results if r.error_flag == "PAGE_NOT_FOUND"),
            "access_forbidden": sum(1 for r in self.results if r.error_flag == "ACCESS_FORBIDDEN"),
        }

        # Calculate percentages
        if total > 0:
            stats["yes_pct"] = round(stats["yes_count"] / total * 100, 1)
            stats["no_pct"] = round(stats["no_count"] / total * 100, 1)
            stats["mixed_pct"] = round(stats["mixed_count"] / total * 100, 1)
            stats["unclear_pct"] = round(stats["unclear_count"] / total * 100, 1)
        else:
            stats["yes_pct"] = stats["no_pct"] = stats["mixed_pct"] = stats["unclear_pct"] = 0

        # Get flagged items
        stats["flagged_items"] = [
            r for r in self.results
            if r.salesforce_content == "UNCLEAR" or r.error_flag != "NONE"
        ]

        return stats


# =============================================================================
# CSV OUTPUT
# =============================================================================

class CsvWriter:
    """Writes results to CSV format."""

    @staticmethod
    def escape_csv_field(value: str) -> str:
        """Escape a field for CSV output."""
        if not value:
            return ""
        # If contains comma, quote, or newline, wrap in quotes
        if ',' in value or '"' in value or '\n' in value:
            # Escape quotes by doubling them
            value = value.replace('"', '""')
            return f'"{value}"'
        return value

    @classmethod
    def write_results(cls, results: List[AuthorResult], output_path: str):
        """Write results to CSV file."""
        with open(output_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f, quoting=csv.QUOTE_MINIMAL)

            # Header
            writer.writerow([
                "Author Name",
                "Salesforce Content",
                "Article Count",
                "Verification Notes",
                "Error/Flag"
            ])

            # Data rows
            for result in results:
                writer.writerow([
                    result.author_name,
                    result.salesforce_content,
                    result.article_count,
                    result.verification_notes,
                    result.error_flag
                ])

    @staticmethod
    def write_summary(stats: dict, output_path: str):
        """Append summary to output file."""
        summary_path = output_path.replace('.csv', '_summary.txt')

        with open(summary_path, 'w', encoding='utf-8') as f:
            f.write("=" * 60 + "\n")
            f.write("BATCH SUMMARY\n")
            f.write("=" * 60 + "\n\n")
            f.write(f"Generated: {datetime.now().isoformat()}\n\n")
            f.write(f"Total Processed: {stats['total_processed']}\n")
            f.write(f"Successfully Verified: {stats['total_processed'] - stats['error_count']}\n")
            f.write(f"Pages with Errors: {stats['error_count']}\n")
            f.write(f"  - Access Forbidden: {stats['access_forbidden']}\n")
            f.write(f"  - Page Not Found: {stats['page_not_found']}\n\n")

            f.write("Salesforce Content Distribution:\n")
            f.write(f"  YES:     {stats['yes_count']:3d} ({stats['yes_pct']}%)\n")
            f.write(f"  NO:      {stats['no_count']:3d} ({stats['no_pct']}%)\n")
            f.write(f"  MIXED:   {stats['mixed_count']:3d} ({stats['mixed_pct']}%)\n")
            f.write(f"  UNCLEAR: {stats['unclear_count']:3d} ({stats['unclear_pct']}%)\n\n")

            if stats['flagged_items']:
                f.write("=" * 60 + "\n")
                f.write("FLAGGED FOR MANUAL REVIEW\n")
                f.write("=" * 60 + "\n\n")

                for item in stats['flagged_items']:
                    f.write(f"- {item.author_name}\n")
                    f.write(f"  URL: {item.url}\n")
                    f.write(f"  Status: {item.salesforce_content} | Error: {item.error_flag}\n")
                    f.write(f"  Notes: {item.verification_notes[:100]}...\n\n")

        print(f"\nSummary written to: {summary_path}")


# =============================================================================
# MAIN
# =============================================================================

def main():
    parser = argparse.ArgumentParser(
        description="Analyze Salesforce Ben author profiles for content classification.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
    python salesforce_ben_analyzer.py authors.json output.csv
    python salesforce_ben_analyzer.py -v authors.json output.csv

Input JSON format:
    [
        {"batch_index": 1, "salesforce_ben_url": "https://www.salesforceben.com/author/name/"},
        ...
    ]

Output:
    - CSV file with columns: Author Name, Salesforce Content, Article Count, Verification Notes, Error/Flag
    - Summary text file with statistics and flagged items
        """
    )

    parser.add_argument("input_file", help="JSON file containing author URLs")
    parser.add_argument("output_file", help="Output CSV file path")
    parser.add_argument("-v", "--verbose", action="store_true", help="Verbose output")
    parser.add_argument("--batch-size", type=int, default=50, help="Process in batches of N (default: 50)")
    parser.add_argument("--start-index", type=int, default=0, help="Start from index N (for resuming)")

    args = parser.parse_args()

    # Load input
    print(f"Loading URLs from: {args.input_file}")
    try:
        with open(args.input_file, 'r', encoding='utf-8') as f:
            all_urls = json.load(f)
    except FileNotFoundError:
        print(f"Error: Input file not found: {args.input_file}")
        sys.exit(1)
    except json.JSONDecodeError as e:
        print(f"Error: Invalid JSON in input file: {e}")
        sys.exit(1)

    # Apply start index and batch size
    urls = all_urls[args.start_index:args.start_index + args.batch_size]

    print(f"Processing {len(urls)} authors (starting at index {args.start_index})")
    print("-" * 60)

    # Process batch
    processor = BatchProcessor()
    start_time = time.time()

    results = processor.process_batch(urls)

    elapsed = time.time() - start_time
    print("-" * 60)
    print(f"Completed in {elapsed:.1f} seconds ({elapsed/len(urls):.1f}s per author)")

    # Generate stats
    stats = processor.get_summary_stats()

    # Write output
    CsvWriter.write_results(results, args.output_file)
    print(f"\nCSV written to: {args.output_file}")

    CsvWriter.write_summary(stats, args.output_file)

    # Print summary
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    print(f"Total: {stats['total_processed']}")
    print(f"YES: {stats['yes_count']} ({stats['yes_pct']}%)")
    print(f"NO: {stats['no_count']} ({stats['no_pct']}%)")
    print(f"MIXED: {stats['mixed_count']} ({stats['mixed_pct']}%)")
    print(f"UNCLEAR: {stats['unclear_count']} ({stats['unclear_pct']}%)")
    print(f"Errors: {stats['error_count']}")
    print("=" * 60)


if __name__ == "__main__":
    main()
