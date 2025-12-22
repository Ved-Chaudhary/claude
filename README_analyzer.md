# Salesforce Ben Author Analyzer

A Python script to analyze Salesforce Ben author profiles and extract structured data about their content.

## Features

- **Automated Analysis**: Processes author profile pages and samples articles
- **Content Classification**: Determines if authors write Salesforce-related content (YES/NO/MIXED/UNCLEAR)
- **Article Counting**: Extracts article counts with pagination handling
- **Rate Limiting**: Built-in delays and retries to respect server limits
- **User-Agent Rotation**: Rotates browser user-agents to avoid blocking
- **CSV Output**: Generates Google Sheets-compatible CSV files
- **Summary Reports**: Creates detailed summary statistics and flagged items

## Installation

```bash
# Install dependencies
pip install -r requirements.txt
```

## Usage

### Basic Usage

```bash
python salesforce_ben_analyzer.py input.json output.csv
```

### Options

```bash
python salesforce_ben_analyzer.py --help

Options:
  -v, --verbose       Verbose output
  --batch-size N      Process in batches of N (default: 50)
  --start-index N     Start from index N (for resuming interrupted runs)
```

### Examples

```bash
# Process all authors from JSON file
python salesforce_ben_analyzer.py authors.json results.csv

# Process only first 10 authors
python salesforce_ben_analyzer.py authors.json results.csv --batch-size 10

# Resume from author #50
python salesforce_ben_analyzer.py authors.json results.csv --start-index 50
```

## Input Format

JSON array of author objects:

```json
[
  {
    "batch_index": 1,
    "salesforce_ben_url": "https://www.salesforceben.com/author/author-name/"
  },
  {
    "batch_index": 2,
    "salesforce_ben_url": "https://www.salesforceben.com/author/another-author/"
  }
]
```

## Output

### CSV File (output.csv)

```csv
Author Name,Salesforce Content,Article Count,Verification Notes,Error/Flag
John Smith,YES,47,"Sampled 2 articles; all Salesforce-related. Keywords: apex, lightning",NONE
Jane Doe,NO,12,"Sampled 2 articles; none Salesforce-related",NONE
```

### Summary File (output_summary.txt)

Contains:
- Total processed count
- Salesforce content distribution (YES/NO/MIXED/UNCLEAR)
- Error statistics
- List of flagged items requiring manual review

## Content Classification

### Salesforce Content (YES)

Articles about:
- Salesforce features, releases, updates
- Admin topics: configuration, data management, security
- Development: Apex, Visualforce, LWC, APIs
- Ecosystem: Slack, Tableau, Einstein AI, MuleSoft
- Certifications, migrations, best practices

### Non-Salesforce Content (NO)

- Generic business advice
- Other CRM platforms (Dynamics, HubSpot)
- Unrelated technology topics

### Mixed Content (MIXED)

Author has published articles in both categories.

### Unclear (UNCLEAR)

Cannot determine from available samples.

## Error Codes

| Code | Meaning |
|------|---------|
| NONE | No errors |
| PAGE_NOT_FOUND | 404 error |
| ACCESS_FORBIDDEN | 403 blocked access |
| TIMEOUT | Request timeout |
| NO_CONTENT_SECTION_FOUND | No articles section on page |
| PROCESSING_ERROR | Script error during processing |

## Rate Limiting

The script includes built-in rate limiting:
- 1-3 second random delay between requests
- Exponential backoff on failures (2s, 4s, 8s)
- Maximum 3 retries per request

## Handling Blocked Access

If the site blocks automated access (403 errors), consider:
1. Increasing delays between requests
2. Using a proxy service
3. Running from a different IP/location
4. Manual verification for flagged items

## License

MIT License
