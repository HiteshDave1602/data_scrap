"""
Google Maps scraper using Playwright.
Extracts business information including name, address, phone, and website.
"""

import asyncio
import random
from typing import List, Dict
from playwright.async_api import async_playwright, TimeoutError as PlaywrightTimeoutError

from utils.helpers import log, retry, clean_text
from utils.proxy_manager import get_random_proxy
from utils.user_agents import get_random_user_agent
import config


class GoogleMapsScraper:
    """Scraper for Google Maps business listings."""
    
    def __init__(self):
        """Initialize the scraper."""
        self.results = []
    
    @retry(max_attempts=2, delay=1.0)
    async def scrape_businesses(self, keyword: str, location: str, max_results: int = 50) -> List[Dict]:
        """
        Scrape businesses from Google Maps with automatic proxy rotation.
        
        Args:
            keyword: Search keyword (e.g., "restaurants")
            location: Location to search in (e.g., "New York")
            max_results: Maximum number of results to scrape
        
        Returns:
            List of dictionaries containing business information
        """
        log(f"Starting Playwright scrape for '{keyword}' in '{location}'")
        
        all_businesses = []
        rotation_interval = getattr(config, 'PROXY_ROTATION_INTERVAL', 75)
        
        # Calculate how many rotation cycles we need
        cycles = (max_results + rotation_interval - 1) // rotation_interval
        
        for cycle in range(cycles):
            start_idx = cycle * rotation_interval
            end_idx = min((cycle + 1) * rotation_interval, max_results)
            cycle_target = end_idx - start_idx
            
            if cycle > 0:
                log(f"🔄 Rotating proxy for cycle {cycle + 1}/{cycles} (businesses {start_idx + 1}-{end_idx})")
            
            try:
                # Scrape with new proxy for this cycle
                businesses = await self._scrape_with_context(
                    keyword, 
                    location, 
                    cycle_target,
                    start_idx
                )
                all_businesses.extend(businesses)
                
                # Stop if we got fewer results than expected (end of available data)
                if len(businesses) < cycle_target and len(businesses) > 0:
                    log(f"Received {len(businesses)} results, less than target {cycle_target}. Stopping.", "INFO")
                    break
                    
                if len(businesses) == 0:
                    log("No more results available", "INFO")
                    break
                
                # Small delay between rotation cycles
                if cycle < cycles - 1:
                    await asyncio.sleep(random.uniform(2, 4))
                    
            except Exception as e:
                log(f"Error in cycle {cycle + 1}: {e}", "ERROR")
                if len(all_businesses) > 0:
                    log(f"Returning {len(all_businesses)} businesses collected so far", "WARNING")
                    break
                else:
                    raise
        
        self.results = all_businesses
        return all_businesses
    
    async def _scrape_with_context(self, keyword: str, location: str, max_results: int, offset: int = 0) -> List[Dict]:
        """
        Scrape businesses using a fresh browser context with a new proxy.
        
        Args:
            keyword: Search keyword
            location: Location
            max_results: Max results for this context
            offset: Starting offset (for logging/pagination)
        
        Returns:
            List of business dictionaries
        """
    async def _scrape_with_context(self, keyword: str, location: str, max_results: int, offset: int = 0) -> List[Dict]:
        """
        Scrape businesses using a fresh browser context with a new proxy.
        
        Args:
            keyword: Search keyword
            location: Location
            max_results: Max results for this context
            offset: Starting offset (for logging/pagination)
        
        Returns:
            List of business dictionaries
        """
        async with async_playwright() as p:
            # Get random proxy and user agent for this context
            proxy = get_random_proxy()
            user_agent = get_random_user_agent()
            
            # Browser launch options
            launch_options = {
                'headless': True,  # Set to False to see the browser
                'args': [
                    '--no-sandbox',
                    '--disable-setuid-sandbox',
                    '--disable-dev-shm-usage',
                    '--disable-blink-features=AutomationControlled'
                ]
            }
            
            # Context options
            context_options = {
                'user_agent': user_agent,
                'viewport': {'width': 1920, 'height': 1080},
                'locale': 'en-US',
            }
            
            if proxy:
                context_options['proxy'] = proxy
                log(f"Using proxy: {proxy.get('server', 'N/A')}")
            
            log(f"Using user agent: {user_agent[:50]}...")
            
            browser = await p.chromium.launch(**launch_options)
            context = await browser.new_context(**context_options)
            
            # Add stealth scripts
            await context.add_init_script("""
                Object.defineProperty(navigator, 'webdriver', {
                    get: () => undefined
                });
            """)
            
            page = await context.new_page()
            
            try:
                # Navigate to Google Maps
                search_query = f"{keyword} in {location}"
                maps_url = f"https://www.google.com/maps/search/{search_query.replace(' ', '+')}"
                
                log(f"Navigating to Google Maps...")
                # Use 'domcontentloaded' instead of 'networkidle' for better reliability
                await page.goto(maps_url, wait_until='domcontentloaded', timeout=30000)
                
                # Wait for results to load
                log("Waiting for results to load...")
                await asyncio.sleep(random.uniform(2, 3))
                
                # Handle cookie consent first
                try:
                    # Look for common consent buttons
                    consent_buttons = [
                        'button:has-text("Accept all")',
                        'button:has-text("Accept")',
                        'button:has-text("I agree")',
                        'button:has-text("Agree")',
                        'button[aria-label*="Accept"]',
                        'button[aria-label*="agree"]',
                        'form[action*="consent"] button',
                    ]
                    
                    for selector in consent_buttons:
                        try:
                            button = page.locator(selector).first
                            if await button.count() > 0 and await button.is_visible(timeout=2000):
                                await button.click(timeout=5000)
                                log("Clicked cookie consent button", "SUCCESS")
                                await asyncio.sleep(2)
                                break
                        except:
                            continue
                except Exception as e:
                    log(f"No cookie consent found or already handled", "INFO")
                
                # Wait for the page to stabilize after consent
                await asyncio.sleep(2)
                
                # Check if results loaded
                try:
                    await page.wait_for_selector('div[role="feed"]', timeout=15000)
                    log("Results loaded successfully")
                except PlaywrightTimeoutError:
                    log("No results feed found, trying alternative selectors...", "WARNING")
                    # Check page content for debugging
                    try:
                        # Take a screenshot for debugging
                        await page.screenshot(path='output/debug_screenshot.png')
                        log("Saved debug screenshot to output/debug_screenshot.png")
                    except:
                        pass
                
                # Scroll to load more results
                results_count = await self._scroll_results(page, max_results)
                log(f"Loaded {results_count} business listings")
                
                # Extract business data
                businesses = await self._extract_businesses(page, max_results, offset)
                
                log(f"Successfully extracted {len(businesses)} businesses from this context", "SUCCESS")
                return businesses
                
            except PlaywrightTimeoutError as e:
                log(f"Timeout error: {str(e)}", "ERROR")
                raise
            except Exception as e:
                log(f"Error during scraping: {str(e)}", "ERROR")
                raise
            finally:
                await browser.close()
    
    async def _scroll_results(self, page, max_results: int) -> int:
        """
        Scroll through the results panel to load more businesses.
        
        Args:
            page: Playwright page object
            max_results: Maximum results to load
        
        Returns:
            Number of results loaded
        """
        log("Scrolling to load more results...")
        
        # Find the scrollable container
        scrollable_div = 'div[role="feed"]'
        
        # Check if feed exists
        try:
            feed_exists = await page.locator(scrollable_div).count()
            if feed_exists == 0:
                log("Results feed not found, trying to search again...", "WARNING")
                return 0
        except:
            return 0
        
        previous_count = 0
        scroll_attempts = 0
        max_scroll_attempts = 20
        
        while scroll_attempts < max_scroll_attempts:
            try:
                # Get current count of business links
                current_count = await page.locator('a.hfpxzc').count()
                
                if current_count >= max_results:
                    log(f"Reached target of {max_results} results")
                    break
                
                if current_count == previous_count:
                    scroll_attempts += 1
                    if scroll_attempts >= 3:
                        log(f"No new results after scrolling, stopping at {current_count} results")
                        break
                else:
                    scroll_attempts = 0
                    previous_count = current_count
                    log(f"Loaded {current_count} results so far...")
                
                # Scroll within the feed
                await page.evaluate(f'''
                    const feed = document.querySelector('{scrollable_div}');
                    if (feed) {{
                        feed.scrollTop = feed.scrollHeight;
                    }}
                ''')
                
                await asyncio.sleep(random.uniform(1.5, 2.5))
                
            except Exception as e:
                log(f"Scroll error: {str(e)}", "WARNING")
                break
        
        return previous_count
    
    async def _extract_businesses(self, page, max_results: int, offset: int = 0) -> List[Dict]:
        """
        Extract business information from the loaded results.
        
        Args:
            page: Playwright page object
            max_results: Maximum number of businesses to extract
            offset: Starting number for logging (e.g., if this is batch 2, offset=100)
        
        Returns:
            List of business data dictionaries
        """
        log("Extracting business information...")
        businesses = []
        
        # Try multiple selectors to find business links
        business_links = []
        selectors_to_try = [
            'a.hfpxzc',  # Main business link class
            'a[href*="/maps/place/"]',  # Any link with place URL
            'div[role="feed"] a[aria-label]',  # Links with aria-label in feed
        ]
        
        for selector in selectors_to_try:
            try:
                links = await page.locator(selector).all()
                if len(links) > 0:
                    business_links = links
                    log(f"Found {len(links)} business links using selector: {selector}")
                    break
            except:
                continue
        
        if not business_links:
            log("No business links found with any selector", "ERROR")
            return businesses
        
        for idx, link in enumerate(business_links[:max_results]):
            try:
                # Scroll link into view
                await link.scroll_into_view_if_needed(timeout=5000)
                await asyncio.sleep(0.5)
                
                # Click on the business link to open details
                await link.click(timeout=10000, force=True)
                await asyncio.sleep(random.uniform(2, 3))
                
                # Extract information from the details panel
                business_data = await self._extract_business_details(page)
                
                if business_data and business_data.get('name'):
                    businesses.append(business_data)
                    log(f"Extracted {offset + len(businesses)}/{offset + min(len(business_links), max_results)}: {business_data.get('name', 'Unknown')}")
                
                # Random delay to avoid detection
                await asyncio.sleep(random.uniform(1, 2))
                
            except Exception as e:
                log(f"Error extracting business {idx + 1}: {str(e)[:100]}", "WARNING")
                continue
        
        return businesses
    
    async def _extract_business_details(self, page) -> Dict:
        """
        Extract details from the business details panel.
        
        Args:
            page: Playwright page object
        
        Returns:
            Dictionary with business details
        """
        business = {
            'name': '',
            'address': '',
            'phone': '',
            'website': '',
            'email': '',
            'instagram': '',
            'facebook': ''
        }
        
        try:
            # Wait a moment for the details panel to load
            await asyncio.sleep(0.5)
            
            # Business name - try multiple selectors
            try:
                name_element = page.locator('h1.DUwDvf').first
                if await name_element.count() > 0:
                    business['name'] = clean_text(await name_element.inner_text(timeout=5000))
            except:
                try:
                    name_element = page.locator('h1').first
                    if await name_element.count() > 0:
                        business['name'] = clean_text(await name_element.inner_text(timeout=5000))
                except:
                    pass
            
            # Address - try multiple approaches
            try:
                address_element = page.locator('button[data-item-id="address"]').first
                if await address_element.count() > 0:
                    business['address'] = clean_text(await address_element.inner_text(timeout=5000))
            except:
                try:
                    # Alternative: look for address in aria-label
                    address_element = page.locator('[data-item-id="address"]').first
                    if await address_element.count() > 0:
                        business['address'] = clean_text(await address_element.inner_text(timeout=5000))
                except:
                    pass
            
            # Phone - extract from data attribute
            try:
                phone_element = page.locator('button[data-item-id^="phone"]').first
                if await phone_element.count() > 0:
                    phone_text = await phone_element.get_attribute('data-item-id', timeout=5000)
                    if phone_text:
                        business['phone'] = phone_text.replace('phone:tel:', '').replace('phone:', '')
            except:
                pass
            
            # Website
            try:
                website_element = page.locator('a[data-item-id="authority"]').first
                if await website_element.count() > 0:
                    business['website'] = await website_element.get_attribute('href', timeout=5000)
            except:
                pass
            
        except Exception as e:
            log(f"Error extracting details: {str(e)}", "WARNING")
        
        return business


async def scrape_google_maps(keyword: str, location: str, max_results: int = 50) -> List[Dict]:
    """
    Main function to scrape Google Maps.
    
    Args:
        keyword: Search keyword
        location: Search location
        max_results: Maximum results to return
    
    Returns:
        List of business dictionaries
    """
    scraper = GoogleMapsScraper()
    results = await scraper.scrape_businesses(keyword, location, max_results)
    return results


if __name__ == "__main__":
    # Test the scraper
    async def test():
        keyword = input("Enter search keyword: ")
        location = input("Enter location: ")
        
        results = await scrape_google_maps(keyword, location, max_results=10)
        
        print(f"\n{'='*50}")
        print(f"Found {len(results)} businesses:")
        for i, business in enumerate(results, 1):
            print(f"\n{i}. {business['name']}")
            print(f"   Address: {business['address']}")
            print(f"   Phone: {business['phone']}")
            print(f"   Website: {business['website']}")
    
    asyncio.run(test())
