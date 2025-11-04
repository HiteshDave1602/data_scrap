"""
Debug script to test Google Maps scraping with visible browser.
This helps identify issues with cookie consent, selectors, etc.
"""

import asyncio
from playwright.async_api import async_playwright

async def debug_scrape():
    """Run a debug scrape with visible browser."""
    
    keyword = "restaurants"
    location = "surat"
    
    async with async_playwright() as p:
        # Launch browser in visible mode
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context(
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            viewport={'width': 1920, 'height': 1080}
        )
        
        page = await context.new_page()
        
        # Navigate to Google Maps
        search_query = f"{keyword} in {location}"
        maps_url = f"https://www.google.com/maps/search/{search_query.replace(' ', '+')}"
        
        print(f"Navigating to: {maps_url}")
        await page.goto(maps_url)
        
        # Wait and let user see what's happening
        print("\nWaiting 5 seconds...")
        await asyncio.sleep(5)
        
        # Check for cookie consent
        print("\nChecking for cookie consent...")
        consent_buttons = [
            'button:has-text("Accept all")',
            'button:has-text("Accept")',
            'button:has-text("Reject all")',
            'form[action*="consent"] button',
        ]
        
        for selector in consent_buttons:
            try:
                button = page.locator(selector).first
                count = await button.count()
                if count > 0:
                    print(f"  Found consent button: {selector}")
                    is_visible = await button.is_visible()
                    print(f"  Is visible: {is_visible}")
                    if is_visible:
                        print(f"  Clicking...")
                        await button.click()
                        print(f"  ✓ Clicked!")
                        await asyncio.sleep(3)
                        break
            except Exception as e:
                print(f"  Error with {selector}: {e}")
        
        print("\nWaiting 3 more seconds after consent...")
        await asyncio.sleep(3)
        
        # Check for results feed
        print("\nChecking for results feed...")
        feed = page.locator('div[role="feed"]')
        feed_count = await feed.count()
        print(f"  Feed count: {feed_count}")
        
        if feed_count > 0:
            print("  ✓ Feed found!")
            
            # Check for business links
            links = page.locator('a.hfpxzc')
            link_count = await links.count()
            print(f"  Business links found: {link_count}")
            
            if link_count > 0:
                print("\n  First 3 business names:")
                for i in range(min(3, link_count)):
                    try:
                        link = links.nth(i)
                        aria_label = await link.get_attribute('aria-label')
                        print(f"    {i+1}. {aria_label}")
                    except:
                        pass
        else:
            print("  ✗ Feed not found!")
            print("\n  Page title:", await page.title())
            
            # Save screenshot
            await page.screenshot(path='output/debug_no_feed.png')
            print("  Saved screenshot to output/debug_no_feed.png")
        
        print("\n" + "="*60)
        print("Browser will stay open for 30 seconds for inspection...")
        print("="*60)
        await asyncio.sleep(30)
        
        await browser.close()
        print("\nDebug complete!")


if __name__ == "__main__":
    print("="*60)
    print("GOOGLE MAPS SCRAPER - DEBUG MODE")
    print("="*60)
    print("\nThis will open a visible browser window.")
    print("Watch the browser to see what's happening.\n")
    
    asyncio.run(debug_scrape())
