# 🚀 Quick Start Guide

Get up and running in 5 minutes!

## ⚡ Installation Steps

### 1️⃣ Install Dependencies

Open PowerShell in this directory and run:

```powershell
pip install -r requirements.txt
```

### 2️⃣ Install Playwright Browsers

```powershell
playwright install
```

This will download Chromium (required for scraping).

---

## 🎯 Basic Usage

### Run the scraper:

```powershell
python main.py
```

### Follow the prompts:

```
🔍 Enter search keyword: coffee shops
📍 Enter location: New York
📊 Max results to scrape: 20
```

### Wait for completion:

The scraper will:
1. ✅ Search Google Maps
2. ✅ Extract business data
3. ✅ Fetch emails & social media
4. ✅ Save to `output/data.csv`

---

## 📊 View Results

Open `output/data.csv` in Excel or any spreadsheet software.

You'll see columns:
- Name
- Address
- Phone
- Website
- Email
- Instagram
- Facebook

---

## 🔧 Optional: Add Proxies

If you have proxies, edit `.env`:

```env
PROXIES=http://proxy1.com:8000,http://proxy2.com:8000
```

---

## 💡 Tips

### Get Better Results:
- Use specific keywords ("Italian restaurants" vs "restaurants")
- Try different locations
- Start with smaller numbers (10-20) for testing

### Avoid Blocks:
- Don't scrape too many results at once (keep under 100)
- Add delays if needed
- Use proxies for large-scale scraping

### Troubleshooting:
- **No results?** Check your internet connection
- **Timeout errors?** Reduce max_results
- **Import errors?** Run `pip install -r requirements.txt` again

---

## 🎉 That's It!

You're ready to scrape! Check `README.md` for advanced features.

**Happy scraping!** 🗺️✨
