# 📋 Project Summary

## Smart Google Maps Business Scraper

A production-ready Python application for scraping business data from Google Maps with intelligent enrichment capabilities.

---

## 🎯 What It Does

This scraper:
1. **Searches Google Maps** for businesses based on your keyword and location
2. **Extracts basic information**: Name, Address, Phone, Website
3. **Enriches data** by visiting websites to find: Email, Instagram, Facebook
4. **Exports to CSV** with timestamps and proper formatting
5. **Avoids detection** using proxies, user-agent rotation, and stealth techniques

---

## 📦 Components

### Core Files

| File | Purpose |
|------|---------|
| `main.py` | Main orchestrator - runs the complete workflow |
| `playwright_scraper.py` | Google Maps scraping with Playwright |
| `scrapegraph_enricher.py` | Website scraping for emails & social media |
| `config.py` | Configuration settings (optional, for customization) |

### Utilities (`utils/`)

| File | Purpose |
|------|---------|
| `proxy_manager.py` | Handles proxy rotation |
| `user_agents.py` | Provides random user agents |
| `helpers.py` | Logging, retry logic, utilities |

### Setup & Documentation

| File | Purpose |
|------|---------|
| `requirements.txt` | Python dependencies |
| `.env` | Environment variables (proxies, API keys) |
| `setup.ps1` | Automated setup script for Windows |
| `test_installation.py` | Verify installation |
| `README.md` | Full documentation |
| `QUICKSTART.md` | Quick start guide |

---

## 🔧 How It Works

### Step 1: Playwright Scraper
```
User Input → Google Maps Search → Scroll Results → Extract Data
  ↓
[Name, Address, Phone, Website]
```

**Features:**
- Async/await for speed
- Proxy rotation support
- User-agent rotation
- Stealth mode (hides automation)
- Retry logic with exponential backoff
- Random delays to mimic human behavior

### Step 2: ScrapeGraph Enricher
```
Website URLs → Fetch HTML → Extract Patterns → Enrich Data
  ↓
[Email, Instagram, Facebook]
```

**Extraction Methods:**
- Regex patterns for emails
- Link parsing for social media
- BeautifulSoup for HTML parsing
- Async HTTP requests for speed
- Fallback handling for missing data

### Step 3: Data Export
```
Merged Data → Pandas DataFrame → CSV Export
  ↓
output/data.csv
```

**Output Features:**
- UTF-8 with BOM (Excel-compatible)
- Timestamped filenames
- Intermediate saves (every 10 records)
- Summary statistics

---

## 🛡️ Anti-Detection Features

### Implemented:
✅ User-agent rotation (15+ realistic agents)
✅ Proxy support with authentication
✅ Random delays (1-3 seconds)
✅ Stealth mode (removes webdriver flag)
✅ Headless browser option
✅ Retry logic with backoff

### Best Practices:
- Don't scrape > 100 results at once
- Use proxies for large-scale scraping
- Respect rate limits
- Add custom delays if needed

---

## 📊 Data Fields

| Field | Source | Reliability |
|-------|--------|-------------|
| Name | Google Maps | ⭐⭐⭐⭐⭐ High |
| Address | Google Maps | ⭐⭐⭐⭐⭐ High |
| Phone | Google Maps | ⭐⭐⭐⭐ Good |
| Website | Google Maps | ⭐⭐⭐⭐ Good |
| Email | Website scraping | ⭐⭐⭐ Medium |
| Instagram | Website scraping | ⭐⭐⭐ Medium |
| Facebook | Website scraping | ⭐⭐⭐ Medium |

---

## ⚙️ Configuration Options

Edit `config.py` to customize:

- **Timeouts**: Page load, element wait, fetch timeout
- **Delays**: Min/max delays between actions
- **Browser**: Headless mode, viewport size, locale
- **Output**: Directory, encoding, save intervals
- **Extraction**: Enable/disable specific fields
- **Logging**: Level, color output

---

## 🚀 Performance

### Typical Results:
- **Speed**: ~2-3 seconds per business (basic info)
- **Enrichment**: +1-2 seconds per business with website
- **Total**: ~50 businesses in 3-5 minutes

### Optimization Tips:
- Use `max_results` parameter wisely
- Disable enrichment for faster scraping
- Use proxies to parallelize (future feature)
- Adjust delays in config.py

---

## 🔐 Privacy & Ethics

### Important Notes:
⚠️ This tool is for **educational purposes**
⚠️ Respect website Terms of Service
⚠️ Don't overload servers with requests
⚠️ Use responsibly and ethically

### Recommendations:
- Add reasonable delays
- Don't scrape personal data without consent
- Check robots.txt before scraping
- Consider API alternatives when available

---

## 🐛 Troubleshooting

### Common Issues:

**"Module not found" errors:**
```bash
pip install -r requirements.txt --upgrade
```

**"Playwright not installed:"**
```bash
playwright install
```

**No results found:**
- Check internet connection
- Try different keywords
- Verify Google Maps is accessible

**Timeout errors:**
- Reduce `max_results`
- Increase timeouts in config.py
- Check proxy if using one

**CSV encoding issues:**
- Use `utf-8-sig` encoding
- Open with Excel or Google Sheets
- Convert encoding if needed

---

## 🎨 Customization Examples

### Change User Agents:
Edit `utils/user_agents.py` - add your own user agents to the list

### Add More Data Fields:
1. Modify `playwright_scraper.py` extraction logic
2. Update CSV columns in `main.py`
3. Add new fields to enricher if needed

### Use Different Search Engines:
- Modify URL in `playwright_scraper.py`
- Adjust selectors for the new site
- Update extraction logic

### Add More Social Networks:
Edit `scrapegraph_enricher.py`:
- Add extraction method (e.g., `_extract_twitter`)
- Update `_extract_from_website` method
- Add field to output

---

## 📈 Future Enhancements

Potential improvements:
- [ ] Parallel scraping with multiple browsers
- [ ] Database storage (SQLite, PostgreSQL)
- [ ] Web UI dashboard
- [ ] Scheduled/automated runs
- [ ] More data sources (Yelp, Yellow Pages)
- [ ] Advanced filtering and deduplication
- [ ] Export to JSON, Excel
- [ ] Email validation
- [ ] Phone number formatting

---

## 🤝 Contributing

Ways to contribute:
1. Report bugs or issues
2. Suggest new features
3. Improve documentation
4. Add more extraction methods
5. Optimize performance
6. Add tests

---

## 📚 Dependencies

| Package | Purpose | Version |
|---------|---------|---------|
| playwright | Browser automation | Latest |
| scrapegraphai | AI-powered scraping | Latest |
| pandas | Data manipulation | Latest |
| python-dotenv | Environment variables | Latest |
| fake-useragent | User agent rotation | Latest |
| aiohttp | Async HTTP requests | Latest |
| beautifulsoup4 | HTML parsing | Latest |

---

## 📝 License & Credits

**License**: Educational use only

**Built with:**
- Playwright (Microsoft)
- ScrapeGraphAI
- BeautifulSoup
- aiohttp
- Pandas

**Author**: Created for learning and demonstration

---

## 🎓 Learning Resources

To understand this project better:
- [Playwright Documentation](https://playwright.dev/python/)
- [BeautifulSoup Tutorial](https://www.crummy.com/software/BeautifulSoup/bs4/doc/)
- [Async Python Guide](https://docs.python.org/3/library/asyncio.html)
- [Web Scraping Best Practices](https://scrapeops.io/web-scraping-playbook/)

---

**Happy Scraping! 🎉**
