# ❓ Frequently Asked Questions (FAQ)

---

## 🚀 Getting Started

### Q: What is this project?
**A:** A Python-based web scraper that extracts business information from Google Maps and enriches it with email addresses and social media links from business websites.

### Q: Do I need programming knowledge to use this?
**A:** Basic command-line knowledge is helpful, but the project includes step-by-step guides. Just follow the QUICKSTART.md instructions.

### Q: What platforms does this work on?
**A:** Windows, macOS, and Linux. The setup script (setup.ps1) is for Windows, but you can manually install on any platform.

### Q: Is this free to use?
**A:** Yes! All dependencies are open-source and free.

---

## 💻 Installation

### Q: What version of Python do I need?
**A:** Python 3.8 or higher is recommended. Check with: `python --version`

### Q: How do I install dependencies?
**A:**
```bash
pip install -r requirements.txt
playwright install
```

### Q: Why do I need to run "playwright install"?
**A:** Playwright needs to download browser binaries (Chromium). This is a one-time setup step.

### Q: The installation failed. What should I do?
**A:** Try:
1. Update pip: `python -m pip install --upgrade pip`
2. Install dependencies one by one
3. Check your internet connection
4. Run: `python test_installation.py` to diagnose issues

### Q: How much disk space do I need?
**A:** Approximately 500MB (mostly for Playwright's Chromium browser).

---

## 🔧 Usage

### Q: How do I run the scraper?
**A:** Simply run: `python main.py` and follow the prompts.

### Q: What should I enter for "keyword"?
**A:** Any business type or category, like:
- "restaurants"
- "coffee shops"
- "dentists"
- "gyms"
- "hotels"

### Q: What should I enter for "location"?
**A:** Any city, state, or region, like:
- "New York"
- "Los Angeles, CA"
- "Manhattan"
- "London, UK"

### Q: How many results can I scrape?
**A:** You can set any number, but we recommend:
- Testing: 10-20 results
- Regular use: 50-100 results
- Large scale: Use proxies and scrape in batches

### Q: How long does it take?
**A:**
- Basic scraping: ~2-3 seconds per business
- With enrichment: ~4-5 seconds per business
- 50 businesses: ~3-5 minutes total

---

## 📊 Results & Output

### Q: Where are the results saved?
**A:** In the `output/` directory as CSV files:
- `data.csv` - Latest results
- `{keyword}_{location}_{timestamp}.csv` - Timestamped backup

### Q: What format is the output?
**A:** CSV (Comma-Separated Values) - opens in Excel, Google Sheets, or any spreadsheet software.

### Q: Why are some fields empty?
**A:** 
- Not all businesses have websites
- Some websites don't display email/social media publicly
- Some sites block automated scraping
- This is normal and expected

### Q: Can I export to Excel/JSON?
**A:** Currently CSV only, but you can:
- Open CSV in Excel and save as .xlsx
- Use pandas to convert: `df.to_json()` or `df.to_excel()`

### Q: How accurate is the data?
**A:**
- Google Maps data (Name, Address, Phone): Very accurate
- Website: Usually accurate
- Email/Social: Depends on website structure (70-80% success rate)

---

## 🛡️ Proxies & Detection

### Q: Do I need proxies?
**A:** No, but they help:
- **Without proxies**: Fine for small scraping jobs (< 100 results)
- **With proxies**: Better for larger jobs or frequent use

### Q: How do I add proxies?
**A:** Edit `.env` file:
```env
PROXIES=http://proxy1.com:8000,http://proxy2.com:8000
```

### Q: What proxy format should I use?
**A:**
- Without auth: `http://host:port`
- With auth: `http://username:password@host:port`

### Q: Where can I get proxies?
**A:** Proxy services (paid):
- Bright Data
- Oxylabs
- SmartProxy
- ScraperAPI

**Note**: Free proxies often don't work well.

### Q: I'm getting blocked. What should I do?
**A:**
1. Add proxies (see above)
2. Reduce scraping speed (increase delays in config.py)
3. Scrape fewer results at a time
4. Use different keywords/locations
5. Wait and try again later

---

## ⚙️ Configuration

### Q: How do I customize the scraper?
**A:** Edit `config.py` to change:
- Timeouts
- Delays between requests
- Browser settings
- Output preferences
- Logging levels

### Q: Can I disable email/social extraction?
**A:** Yes, in `config.py`:
```python
ENABLE_EMAIL_EXTRACTION = False
ENABLE_INSTAGRAM_EXTRACTION = False
ENABLE_FACEBOOK_EXTRACTION = False
```

### Q: Can I run the browser in visible mode (not headless)?
**A:** Yes, in `config.py`:
```python
HEADLESS = False
```

### Q: How do I change the delay between requests?
**A:** In `config.py`:
```python
MIN_DELAY = 2.0  # seconds
MAX_DELAY = 5.0  # seconds
```

---

## 🐛 Troubleshooting

### Q: "Module not found" error
**A:** Install the missing module:
```bash
pip install [module-name]
# or reinstall everything:
pip install -r requirements.txt
```

### Q: "Playwright not installed" error
**A:**
```bash
playwright install
```

### Q: Browser opens but nothing happens
**A:**
- Check your internet connection
- Try different keywords/locations
- Increase timeout in config.py
- Check if Google Maps is accessible in your region

### Q: Getting timeout errors
**A:**
- Reduce max_results
- Increase timeouts in config.py
- Check internet speed
- Try without proxy

### Q: No data extracted
**A:**
- Google Maps selectors may have changed
- Try running in non-headless mode (set HEADLESS=False)
- Check the console for error messages
- Update Playwright: `pip install playwright --upgrade`

### Q: CSV file is corrupted/unreadable
**A:**
- Try opening with Google Sheets instead of Excel
- Change encoding in config.py to 'utf-8'
- Use a text editor to view raw content

### Q: Scraper is very slow
**A:**
- This is normal (needs to mimic human behavior)
- Reduce delays in config.py (not recommended)
- Disable enrichment for faster results
- Your internet speed may be a factor

---

## 🔐 Legal & Ethics

### Q: Is web scraping legal?
**A:** It depends:
- ✅ Scraping publicly available data is generally legal
- ⚠️ Must respect Terms of Service
- ⚠️ Don't scrape personal/private data without consent
- ⚠️ Follow rate limits and robots.txt

**This tool is for educational purposes. Use responsibly.**

### Q: Can I use this for commercial purposes?
**A:** Check Google Maps Terms of Service. Consider using Google Places API for commercial use.

### Q: Will I get banned from Google?
**A:** Possible if you:
- Scrape too aggressively
- Don't use delays
- Scrape thousands of results
- Don't use proxies

**Mitigation**: Use reasonable delays, proxies, and don't overload servers.

### Q: Is this against Google's ToS?
**A:** Automated scraping may violate Terms of Service. Use at your own risk and for educational purposes only.

---

## 🚀 Advanced

### Q: Can I scrape multiple locations at once?
**A:** Not currently, but you can:
1. Run the script multiple times
2. Modify main.py to loop through locations
3. Use separate terminal windows

### Q: Can I schedule automated scraping?
**A:** Yes, use:
- **Windows**: Task Scheduler
- **Linux/Mac**: Cron jobs
- **Python**: `schedule` library

### Q: How do I save to a database instead of CSV?
**A:** Modify `main.py` to use:
- SQLite: Built into Python
- PostgreSQL: Use `psycopg2`
- MongoDB: Use `pymongo`

### Q: Can I add more data fields?
**A:** Yes! Modify:
1. `playwright_scraper.py` - Add extraction logic
2. `scrapegraph_enricher.py` - Add enrichment logic
3. `main.py` - Update CSV columns

### Q: Can I use multiple proxies simultaneously?
**A:** Not currently, but you could:
- Modify proxy_manager.py
- Implement connection pooling
- Use asyncio for parallel requests

### Q: Can I scrape other platforms (Yelp, Yellow Pages)?
**A:** Yes, but you'd need to:
1. Change the URL in playwright_scraper.py
2. Update CSS selectors
3. Modify extraction logic
4. Handle their specific structure

---

## 📈 Performance

### Q: How can I make it faster?
**A:**
- Disable enrichment
- Reduce delays (risky)
- Use faster internet
- Use SSD instead of HDD
- Close other applications

### Q: Can I run multiple instances?
**A:** Yes, but:
- Use different keywords/locations
- Use different proxies for each
- Monitor resource usage (RAM, CPU)

### Q: How much RAM does it need?
**A:** Approximately 500MB-1GB per browser instance.

### Q: Does it support GPU acceleration?
**A:** No, but Playwright uses efficient rendering.

---

## 💡 Tips & Best Practices

### Q: Any tips for better results?
**A:**
1. Use specific keywords ("Italian restaurants" not "food")
2. Include neighborhood names in location
3. Start small (10-20) to test
4. Use proxies for large jobs
5. Scrape during off-peak hours
6. Save intermediate results

### Q: How often can I scrape?
**A:** 
- Without proxies: Once every few hours
- With proxies: More frequently, but be reasonable
- **Recommendation**: Don't scrape same location more than once daily

### Q: What's the success rate?
**A:**
- Basic data (Name, Address): ~98%
- Phone numbers: ~90%
- Websites: ~85%
- Emails: ~60-70%
- Social media: ~70-80%

---

## 🆘 Still Need Help?

### Q: Where can I get support?
**A:** 
1. Check documentation (README.md, QUICKSTART.md)
2. Run test_installation.py to diagnose issues
3. Review error messages carefully
4. Check if issue is listed in this FAQ

### Q: How do I report a bug?
**A:** Include:
- Error message (full traceback)
- Python version
- Operating system
- What you were trying to do
- Steps to reproduce

### Q: Can I contribute to the project?
**A:** Absolutely! Ways to contribute:
- Report bugs
- Suggest features
- Improve documentation
- Submit code improvements
- Share your use cases

---

**Happy Scraping! 🎉**

*Remember: Use responsibly and ethically!*
