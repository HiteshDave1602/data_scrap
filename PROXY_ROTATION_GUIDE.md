# 🔄 Proxy Rotation Guide - Scale to 1000+ Results

## ✅ What's New

Your scraper now **automatically rotates proxies** to avoid IP blocks when scraping thousands of businesses from Google Maps!

### Key Features:
- ✅ **Auto proxy rotation** every 75 businesses (configurable)
- ✅ **Fresh browser context** with each rotation
- ✅ **Scalable to 1000+** results without IP blocks
- ✅ **Chunked processing** for memory efficiency
- ✅ **Fault tolerant** - saves progress after each chunk

---

## 🚀 How It Works

```
Target: 1000 restaurants in Surat

Cycle 1 (Proxy A): Scrape businesses 1-75   → Close browser
Cycle 2 (Proxy B): Scrape businesses 76-150 → Close browser
Cycle 3 (Proxy C): Scrape businesses 151-225 → Close browser
...
Cycle 14 (Proxy N): Scrape businesses 976-1000 → Complete!
```

Each cycle:
1. Launches fresh browser with new random proxy
2. Scrapes up to 75 businesses
3. Closes browser completely
4. Waits 2-4 seconds
5. Repeats with next proxy

---

## 📋 Setup Instructions

### Step 1: Get Proxies

You need **residential or datacenter proxies**. Recommended providers:

**Budget Options:**
- [WebShare](https://www.webshare.io/) - $2.99/month for 10 proxies
- [Proxy-Cheap](https://www.proxy-cheap.com/) - $5/month for 5GB
- [Bright Data](https://brightdata.com/) - Pay as you go

**Premium Options:**
- [Oxylabs](https://oxylabs.io/) - High success rate
- [Smartproxy](https://smartproxy.com/) - Rotating residential IPs

### Step 2: Add Proxies to `.env`

Create or edit `.env` file in your project root:

```env
# Format: http://username:password@host:port
# Or: http://host:port (if no auth)

PROXIES=http://user1:pass1@proxy1.example.com:8000,http://user2:pass2@proxy2.example.com:8000,http://user3:pass3@proxy3.example.com:8000

# Add as many as you have (minimum 5 recommended for 1000+ results)
```

**Example with real values:**
```env
PROXIES=http://john:abc123@45.76.132.45:8000,http://jane:xyz789@104.238.112.67:8000,http://bob:qwe456@207.148.112.199:8000
```

### Step 3: Configure Rotation Interval

Edit [`config.py`](config.py ):

```python
# Rotate proxy after scraping this many businesses
PROXY_ROTATION_INTERVAL = 75  # Default: 75

# Options:
# - 50: More rotation, safer but slower
# - 75: Balanced (recommended)
# - 100: Less rotation, faster but higher risk
```

---

## 🎯 Running for 1000+ Results

```powershell
python main.py
```

**Recommended settings:**
```
🔍 Keyword: restaurants
📍 Location: surat
📊 Max results: 1000              ← Your target
📝 Append to existing data? y
🌐 Enable web search? n           ← Keep OFF (recommended)
💾 Save intermediate files? n
🧹 Keep runs: 5
📦 Chunk size: 100                ← Process 100 at a time
```

**What happens:**
1. **Playwright scrapes** 1000 results with 14 proxy rotations
2. **Chunked enrichment** processes in batches of 100
3. **Data saved** after each chunk to avoid data loss
4. **Final CSV** with all 1000 enriched businesses

**Expected time:**
- Scraping: ~30-45 min (with proxy rotation delays)
- Enrichment: ~15-20 min (100 businesses/chunk, website scraping only)
- **Total: ~45-60 min for 1000 results**

---

## 📊 Proxy Requirements

| Target Results | Min Proxies | Recommended |
|----------------|-------------|-------------|
| 100-500 | 2-3 | 5 |
| 500-1000 | 5 | 10 |
| 1000-2000 | 10 | 15 |
| 2000-5000 | 15 | 25 |

**Why more proxies?**
- Google tracks scraping patterns per IP
- More proxies = better distribution = less blocking
- Proxies rotate randomly from your pool

---

## 🔧 Troubleshooting

### ❌ "No proxies configured" warning
**Problem:** No PROXIES in `.env` file  
**Solution:** Add PROXIES line to `.env` (see Step 2 above)

### ❌ Getting blocked even with proxies
**Problem:** Proxies might be burned/blacklisted  
**Solutions:**
1. Lower `PROXY_ROTATION_INTERVAL` to 50 in [`config.py`](config.py )
2. Use higher quality residential proxies
3. Add more proxies to pool
4. Increase delays between cycles

### ❌ Proxy authentication failing
**Problem:** Wrong proxy format  
**Solution:** Ensure format is exactly:
```
http://username:password@host:port
```
Not:
- ~~https://~~ (must be http://)
- ~~host:port~~ (missing http://)
- ~~@host:port@~~ (double @)

### ❌ Only getting ~36 results instead of 1000
**Problem:** Google Maps limits without proxies  
**Solution:** 
1. Verify proxies are added to `.env`
2. Restart script - it should show "Using proxy: http://..."
3. Check proxies work: test in browser

### ⚠️ Slow performance
**Normal behavior with proxy rotation:**
- 2-4 second delay between each rotation cycle
- This prevents detection and is intentional
- For 1000 results with 75-business cycles = 14 rotations = ~30-40s extra delay
- **Worth it to avoid IP blocks!**

---

## 📈 Performance Optimization

### For Maximum Speed (with proxies):
```python
# config.py
PROXY_ROTATION_INTERVAL = 100  # Less frequent rotation
```

```
# When running
📦 Chunk size: 200  # Larger chunks
🌐 Web search? n    # Keep disabled
```

### For Maximum Reliability:
```python
# config.py
PROXY_ROTATION_INTERVAL = 50  # More frequent rotation
```

```
# When running
📦 Chunk size: 50   # Smaller chunks
🌐 Web search? n    # Keep disabled
```

---

## 💡 Pro Tips

1. **Start small**: Test with 200 results first to verify proxies work
2. **Monitor logs**: Watch for "Using proxy: ..." messages
3. **Use append mode**: Run multiple times to build database incrementally
4. **Free proxies don't work**: Google blocks them instantly - use paid proxies
5. **Residential > Datacenter**: Residential proxies have higher success rate
6. **Disable web search**: DuckDuckGo blocks quickly, stick to website scraping
7. **Check data.csv**: All results accumulate here across runs

---

## 📁 File Structure with Proxy Rotation

```
output/
├── data.csv                              ← Master file (all businesses)
├── restaurants_surat_20251104_140532.csv ← Run 1: 1000 businesses
├── restaurants_surat_20251104_140532_chunk.csv ← Chunk 1: 100
├── restaurants_surat_20251104_140615_chunk.csv ← Chunk 2: 100
├── ...                                   ← More chunks
└── intermediate_restaurants_surat_*.csv  ← Optional intermediate files
```

---

## 🎉 Expected Results

**With proxy rotation (paid proxies):**
- ✅ Can reach 1000+ results
- ✅ No IP blocks
- ✅ ~70-80% data completeness (without web search)
- ✅ Reliable and repeatable

**Without proxies:**
- ❌ Limit: ~200-300 results before block
- ❌ IP block after ~30-45 min
- ⚠️ Have to wait hours before retrying

---

## 🆘 Need Help?

**Common issues:**
1. Can't find good proxies → Try [WebShare](https://www.webshare.io/) for budget option
2. Proxies not working → Verify format in `.env` file
3. Still getting blocks → Lower `PROXY_ROTATION_INTERVAL` to 50
4. Slow performance → Normal with proxy rotation - be patient!
5. Want faster → Disable enrichment temporarily for testing

**Configuration files:**
- Proxies: [`.env`](.env )
- Rotation interval: [`config.py`](config.py ) (line ~38)
- Main script: [`main.py`](main.py )
- Scraper logic: [`playwright_scraper.py`](playwright_scraper.py )

---

## 🔍 How to Test Your Setup

Quick test to verify proxies work:

```powershell
python main.py
```

```
🔍 Keyword: coffee shops
📍 Location: new york
📊 Max results: 150  ← Small test
📝 Append? n
🌐 Web search? n
💾 Intermediate? n
🧹 Keep: 5
📦 Chunk size: 50
```

**Look for in logs:**
```
[INFO] Using proxy: http://45.76.132.45:8000
[INFO] 🔄 Rotating proxy for cycle 2/3 (businesses 76-150)
[INFO] Using proxy: http://104.238.112.67:8000
```

If you see those messages, proxy rotation is working! 🎉

---

## Summary

✅ **With proxies**: Scale to 1000+ results reliably  
✅ **Auto rotation**: Every 75 businesses (configurable)  
✅ **Chunked processing**: Memory efficient, fault tolerant  
✅ **Simple setup**: Just add PROXIES to `.env`  

**You're now ready to scrape thousands of businesses!** 🚀
