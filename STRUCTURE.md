# 📂 Project Structure

```
smart_scraper/
│
├── 📄 main.py                      # Main orchestrator - runs the complete workflow
├── 📄 playwright_scraper.py        # Google Maps scraping engine (Playwright)
├── 📄 scrapegraph_enricher.py      # Website data enrichment (Email + Social)
├── 📄 config.py                    # Configuration settings (optional)
│
├── 📁 utils/                       # Utility modules
│   ├── 📄 __init__.py             # Package initializer
│   ├── 📄 proxy_manager.py        # Proxy rotation logic
│   ├── 📄 user_agents.py          # User-agent rotation
│   └── 📄 helpers.py              # Logging, retry, utilities
│
├── 📁 output/                      # Output directory
│   ├── 📄 data.csv                # Latest scraping results
│   ├── 📄 example_data.csv        # Example output format
│   └── 📄 {keyword}_{location}_{timestamp}.csv  # Timestamped results
│
├── 📄 requirements.txt             # Python dependencies
├── 📄 .env                         # Environment variables (proxies, keys)
├── 📄 .gitignore                   # Git ignore file
│
├── 📄 setup.ps1                    # Automated setup script (PowerShell)
├── 📄 test_installation.py         # Installation verification
│
└── 📚 Documentation/
    ├── 📄 README.md               # Full project documentation
    ├── 📄 QUICKSTART.md           # Quick start guide
    ├── 📄 PROJECT_SUMMARY.md      # Project overview
    ├── 📄 CHANGELOG.md            # Version history
    └── 📄 STRUCTURE.md            # This file
```

---

## 🔄 Data Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER INPUT                              │
│  • Keyword (e.g., "restaurants")                               │
│  • Location (e.g., "New York")                                 │
│  • Max results (e.g., 50)                                      │
└──────────────────────────┬──────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│                   STEP 1: Playwright Scraper                    │
│  • Launch Chromium browser (headless)                          │
│  • Apply random user-agent                                      │
│  • Apply proxy (if configured)                                  │
│  • Navigate to Google Maps                                      │
│  • Search for "{keyword} in {location}"                        │
│  • Scroll to load results                                       │
│  • Click each business card                                     │
│  • Extract: Name, Address, Phone, Website                      │
└──────────────────────────┬──────────────────────────────────────┘
                           │
                           ▼
                    [Basic Data List]
                    • 50 businesses
                    • 4 fields each
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│                  Save Intermediate Results                      │
│  • intermediate_{keyword}_{location}_{timestamp}.csv           │
└──────────────────────────┬──────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│                STEP 2: ScrapeGraph Enricher                     │
│  For each business with a website:                             │
│    • Fetch HTML content (async)                                │
│    • Parse with BeautifulSoup                                  │
│    • Extract email (regex)                                     │
│    • Extract Instagram link                                     │
│    • Extract Facebook link                                      │
│    • Add to business data                                       │
└──────────────────────────┬──────────────────────────────────────┘
                           │
                           ▼
                   [Enriched Data List]
                   • 50 businesses
                   • 7 fields each
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│                    STEP 3: Data Export                          │
│  • Convert to Pandas DataFrame                                  │
│  • Save as CSV (UTF-8 with BOM)                                │
│  • Files:                                                       │
│    - output/data.csv                                           │
│    - output/{keyword}_{location}_{timestamp}.csv              │
└──────────────────────────┬──────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│                      SUCCESS!                                   │
│  • Display summary statistics                                   │
│  • Show file path                                              │
│  • Ready for analysis                                           │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🧩 Module Dependencies

```
main.py
  ├── imports playwright_scraper
  ├── imports scrapegraph_enricher
  └── imports utils.helpers
      └── log(), retry()

playwright_scraper.py
  ├── imports playwright.async_api
  ├── imports utils.proxy_manager
  │     └── get_random_proxy()
  ├── imports utils.user_agents
  │     └── get_random_user_agent()
  └── imports utils.helpers
        └── log(), retry(), clean_text()

scrapegraph_enricher.py
  ├── imports aiohttp
  ├── imports BeautifulSoup
  └── imports utils.helpers
        └── log(), retry()

utils/proxy_manager.py
  └── imports python-dotenv

utils/user_agents.py
  └── (no external dependencies)

utils/helpers.py
  └── imports datetime, functools
```

---

## 🎯 Entry Points

### Main Entry Point
```bash
python main.py
```
→ Runs the interactive CLI scraper

### Test Entry Point
```bash
python test_installation.py
```
→ Verifies installation and dependencies

### Setup Entry Point
```powershell
.\setup.ps1
```
→ Automates installation process

### Module Testing
```bash
python playwright_scraper.py      # Test scraper module
python scrapegraph_enricher.py    # Test enricher module
python utils/helpers.py           # Test utility functions
```

---

## 📦 File Sizes (Approximate)

| File | Size | Lines of Code |
|------|------|---------------|
| main.py | 7 KB | ~200 |
| playwright_scraper.py | 12 KB | ~300 |
| scrapegraph_enricher.py | 10 KB | ~250 |
| utils/proxy_manager.py | 3 KB | ~80 |
| utils/user_agents.py | 2 KB | ~50 |
| utils/helpers.py | 4 KB | ~120 |
| config.py | 4 KB | ~100 |
| **Total Code** | **~42 KB** | **~1100** |

---

## 🔐 Environment Files

### .env (Private - Not in Git)
```env
PROXIES=http://proxy1.com:8000,http://proxy2.com:8000
SCRAPEGRAPH_API_KEY=optional_key
```

### .gitignore
- Excludes: `__pycache__/`, `.env.local`, `output/*.csv`, etc.

---

## 📊 Output Files

### Standard Output
- `output/data.csv` - Always overwritten with latest results
- `output/{keyword}_{location}_{timestamp}.csv` - Timestamped backup

### Intermediate Output
- `output/intermediate_{keyword}_{location}_{timestamp}.csv`
- Saved after Playwright scraping, before enrichment

### Example Output
- `output/example_data.csv` - Shows expected format

---

## 🚀 Execution Flow

1. **User runs**: `python main.py`
2. **Prompts appear**: Keyword, Location, Max Results
3. **Scraper starts**: Playwright launches browser
4. **Data extracted**: Businesses collected from Google Maps
5. **Enrichment begins**: Websites scraped for additional data
6. **Results saved**: CSV files created in output/
7. **Summary shown**: Statistics displayed
8. **Complete!**: User can view results

---

This structure keeps code organized, modular, and maintainable! 🎉
