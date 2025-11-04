"""
Business data enrichment using ScrapeGraphAI.
Extracts email addresses and social media links from websites.
"""

import re
import time
import asyncio
import random
from typing import List, Dict, Optional
import requests
from urllib.parse import urlparse, urljoin
from bs4 import BeautifulSoup

from utils.helpers import log, retry, clean_text
from utils.user_agents import get_random_user_agent


class ScrapeGraphEnricher:
    """Enriches business data with email and social media information."""
    
    def __init__(self):
        """Initialize the enricher."""
        self.email_pattern = re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b')
        self.last_search_time = 0
        self.min_search_delay = 2.0  # Minimum 2 seconds between searches
    async def enrich_data(self, businesses: List[Dict]) -> List[Dict]:
        """
        Enrich business data with email and social media links for businesses
        that already have a website recorded. This method is intentionally
        lightweight and uses the internal async HTTP fetcher where possible.
        """
        log(f"Starting AI/website-based enrichment for {len(businesses)} businesses")
        enriched_businesses = []

        for idx, business in enumerate(businesses, 1):
            website = business.get('website', '')
            if not website:
                enriched_businesses.append(business)
                continue

            log(f"[{idx}/{len(businesses)}] Enriching {business.get('name', 'Unknown')}")
            try:
                # Use the synchronous site fetcher in a thread to avoid blocking
                site_info = await asyncio.to_thread(_scrape_site_for_contacts, website)
                if site_info.get('email') and not business.get('email'):
                    business['email'] = site_info['email']
                if site_info.get('phone') and not business.get('phone'):
                    business['phone'] = site_info['phone']
                if site_info.get('instagram') and not business.get('instagram'):
                    business['instagram'] = site_info['instagram']
                if site_info.get('facebook') and not business.get('facebook'):
                    business['facebook'] = site_info['facebook']
            except Exception as e:
                log(f"   Error enriching {business.get('name')}: {str(e)}", "WARNING")

            enriched_businesses.append(business)
            # polite delay
            await asyncio.sleep(0.5)

        log("AI/website-based enrichment complete", "SUCCESS")
        return enriched_businesses


async def enrich_business_data(businesses: List[Dict], enable_web_search: bool = True) -> List[Dict]:
    """
    Enhanced enrichment pipeline.

    1. Run the existing website-based enrichment for businesses that already
       have a `website` field (via Playwright results).
    2. For any businesses still missing key fields (website/email/instagram/facebook),
       perform a lightweight web search (DuckDuckGo HTML) to find candidate websites
       or social pages and scrape them.

    This function uses `asyncio.to_thread` to run blocking `requests` calls
    in threads so the async loop remains responsive.
    
    Args:
        businesses: List of business dictionaries to enrich
        enable_web_search: If False, skip the web-search fallback (useful if being rate-limited)
    """
    enricher = ScrapeGraphEnricher()

    # Step A: Enrich using existing websites first
    businesses = await enricher.enrich_data(businesses)

    if not enable_web_search:
        log("Web-search fallback disabled, skipping", "INFO")
        return businesses

    log("Starting web-search fallback enrichment for missing fields")

    async def _enrich_one(business: Dict) -> Dict:
        return await asyncio.to_thread(_sync_enrich_one, business)

    # Process sequentially to avoid overwhelming DuckDuckGo
    results = []
    for idx, business in enumerate(businesses, 1):
        try:
            log(f"[{idx}/{len(businesses)}] Web-searching for {business.get('name', 'Unknown')}")
            result = await _enrich_one(business)
            results.append(result)
        except Exception as e:
            log(f"Enrichment task failed: {e}", "ERROR")
            results.append(business)

    log("Web-search fallback enrichment complete", "SUCCESS")
    return results


# ------------------ Synchronous helpers (run in threadpool) ------------------

def _sync_enrich_one(business: Dict) -> Dict:
    """Synchronous fallback enrichment for a single business."""
    name = business.get('name', '').strip()
    address = business.get('address', '')
    place = _extract_place_from_address(address)
    query = f"{name} {place}".strip()

    # Rate limiting: Add random delay between 2-4 seconds
    time.sleep(random.uniform(2.0, 4.0))

    try:
        # 1) Find website if missing
        if not business.get('website'):
            site = _search_for_website(query)
            if site:
                business['website'] = site
            time.sleep(random.uniform(1.5, 3.0))  # Extra delay after search

        # 2) Scrape website for contacts
        if business.get('website'):
            site_info = _scrape_site_for_contacts(business['website'])
            if site_info.get('email') and not business.get('email'):
                business['email'] = site_info['email']
            if site_info.get('phone') and not business.get('phone'):
                business['phone'] = site_info['phone']
            if site_info.get('instagram') and not business.get('instagram'):
                business['instagram'] = site_info['instagram']
            if site_info.get('facebook') and not business.get('facebook'):
                business['facebook'] = site_info['facebook']

        # 3) If socials still missing, search social sites directly
        if not business.get('instagram'):
            time.sleep(random.uniform(2.0, 3.5))  # Delay before search
            ig = _search_for_social(query, 'instagram.com')
            if ig:
                business['instagram'] = ig
        if not business.get('facebook'):
            time.sleep(random.uniform(2.0, 3.5))  # Delay before search
            fb = _search_for_social(query, 'facebook.com')
            if fb:
                business['facebook'] = fb

    except Exception as e:
        log(f"Error enriching '{name}': {e}", "WARNING")

    return business


def _extract_place_from_address(address: str) -> str:
    if not address:
        return ''
    parts = [p.strip() for p in address.split(',') if p.strip()]
    if len(parts) >= 2:
        return parts[-2] + ' ' + parts[-1]
    return parts[-1]


def _search_for_website(query: str) -> Optional[str]:
    """Search DuckDuckGo HTML for an official website for the query."""
    try:
        url = 'https://html.duckduckgo.com/html/'
        params = {'q': f'{query} official website'}
        
        # Rotate user agent for better success
        headers = {
            'User-Agent': get_random_user_agent(),
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate, br',
            'DNT': '1',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        }
        
        # Add retry logic with exponential backoff
        max_retries = 3
        for attempt in range(max_retries):
            try:
                resp = requests.post(url, data=params, headers=headers, timeout=15)
                resp.raise_for_status()
                break
            except requests.exceptions.HTTPError as e:
                if e.response.status_code == 403 and attempt < max_retries - 1:
                    wait_time = (attempt + 1) * 5  # 5, 10, 15 seconds
                    log(f"Got 403, waiting {wait_time}s before retry {attempt + 2}/{max_retries}", "WARNING")
                    time.sleep(wait_time)
                    continue
                raise
            except requests.exceptions.Timeout:
                if attempt < max_retries - 1:
                    time.sleep(3)
                    continue
                raise
        
        soup = BeautifulSoup(resp.text, 'html.parser')

        # Look for result links
        for a in soup.select('a.result__a, a'):
            href = a.get('href')
            if not href:
                continue
            candidate = _clean_search_result_url(href)
            if not candidate:
                continue
            domain = urlparse(candidate).netloc.lower()
            if any(s in domain for s in ('facebook.com', 'instagram.com', 'youtube.com', 'tripadvisor.com', 'zomato')):
                continue
            return candidate
    except Exception as e:
        log(f"Search for website failed for '{query}': {e}", 'WARNING')
    return None


def _search_for_social(query: str, social_domain: str) -> Optional[str]:
    try:
        url = 'https://html.duckduckgo.com/html/'
        params = {'q': f'{query} site:{social_domain}'}
        
        # Rotate user agent
        headers = {
            'User-Agent': get_random_user_agent(),
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate, br',
            'DNT': '1',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        }
        
        # Add retry logic
        max_retries = 2
        for attempt in range(max_retries):
            try:
                resp = requests.post(url, data=params, headers=headers, timeout=15)
                resp.raise_for_status()
                break
            except requests.exceptions.HTTPError as e:
                if e.response.status_code == 403 and attempt < max_retries - 1:
                    time.sleep(5)
                    continue
                raise
            except requests.exceptions.Timeout:
                if attempt < max_retries - 1:
                    time.sleep(3)
                    continue
                raise
        
        soup = BeautifulSoup(resp.text, 'html.parser')
        for a in soup.select('a.result__a, a'):
            href = a.get('href')
            if not href:
                continue
            candidate = _clean_search_result_url(href)
            if candidate and social_domain in candidate:
                return candidate
    except Exception as e:
        log(f"Search for social {social_domain} failed for '{query}': {e}", 'WARNING')
    return None


def _clean_search_result_url(href: str) -> Optional[str]:
    if href.startswith('/l/?kh='):
        m = re.search(r'uddg=(https?%3A%2F%2F[^&]+)', href)
        if m:
            import urllib.parse
            return urllib.parse.unquote(m.group(1))
        return None
    if href.startswith('http'):
        return href
    return None


def _scrape_site_for_contacts(url: str) -> Dict:
    headers = {
        'User-Agent': get_random_user_agent(),
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.5',
        'Connection': 'keep-alive'
    }
    resp = None
    try:
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url
        resp = requests.get(url, headers=headers, timeout=12, allow_redirects=True)
        resp.raise_for_status()
    except Exception:
        # try with both schemes
        if not url.startswith('http'):
            for scheme in ('https://', 'http://'):
                try:
                    r2 = requests.get(scheme + url, headers=headers, timeout=12, allow_redirects=True)
                    r2.raise_for_status()
                    resp = r2
                    url = scheme + url
                    break
                except Exception:
                    resp = None
        if not resp:
            return {}

    html = resp.text
    base = resp.url

    emails = _extract_emails(html)
    phones = _extract_phones(html)
    socials = _extract_social_links(html, base)

    # try contact/about pages if needed
    if (not emails or not phones) and resp:
        contact_candidates = _find_contact_pages(html, base)
        for c in contact_candidates[:3]:
            try:
                r2 = requests.get(c, headers=headers, timeout=10)
                r2.raise_for_status()
                if not emails:
                    emails = _extract_emails(r2.text) or emails
                if not phones:
                    phones = _extract_phones(r2.text) or phones
                socials = {**socials, **_extract_social_links(r2.text, c)}
                if emails and phones:
                    break
            except Exception:
                continue

    return {
        'email': emails[0] if emails else None,
        'phone': phones[0] if phones else None,
        'instagram': socials.get('instagram'),
        'facebook': socials.get('facebook')
    }


def _extract_emails(html: str) -> List[str]:
    found = list({m.group(1) for m in re.finditer(r'href=["\']mailto:([^"\']+)["\']', html, re.I)})
    if not found:
        found = list({m.group(0) for m in re.finditer(r'([A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,})', html)})
    return found


def _extract_phones(html: str) -> List[str]:
    phones = []
    for m in re.finditer(r'href=["\']tel:([+\d\-\s()]+)["\']', html, re.I):
        phones.append(m.group(1).strip())
    for m in re.finditer(r'(\+?\d[\d\-\s()]{6,}\d)', html):
        phones.append(m.group(1).strip())
    def norm(p):
        return re.sub(r'[\s\-()]+', '', p)
    seen = set()
    out = []
    for p in phones:
        n = norm(p)
        if n and n not in seen:
            seen.add(n)
            out.append(p)
    return out


def _extract_social_links(html: str, base_url: str) -> Dict[str, str]:
    soup = BeautifulSoup(html, 'html.parser')
    found = {}
    for a in soup.find_all('a', href=True):
        href = a['href'].strip()
        if 'instagram.com' in href and 'instagram' not in found:
            found['instagram'] = urljoin(base_url, href)
        if 'facebook.com' in href and 'facebook' not in found:
            found['facebook'] = urljoin(base_url, href)
    return found


def _find_contact_pages(html: str, base_url: str) -> List[str]:
    soup = BeautifulSoup(html, 'html.parser')
    candidates = []
    for a in soup.find_all('a', href=True):
        text = (a.get_text() or '').lower()
        href = a['href']
        if any(k in text for k in ('contact', 'contact us', 'about', 'about us', 'reach us')) or any(k in href.lower() for k in ('/contact', '/contact-us', '/about', '/about-us', '/reach-us')):
            candidates.append(urljoin(base_url, href))
    seen = set()
    out = []
    for c in candidates:
        if c not in seen:
            seen.add(c)
            out.append(c)
    return out


if __name__ == '__main__':
    # quick test harness
    async def test():
        test_businesses = [
            {'name': 'Test Coffee Shop', 'address': 'Surat, Gujarat', 'phone': '', 'website': '', 'email': '', 'instagram': '', 'facebook': ''}
        ]
        enriched = await enrich_business_data(test_businesses)
        print(enriched)

    asyncio.run(test())
