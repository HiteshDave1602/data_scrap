"""
Proxy rotation utility.
Manages proxy list and provides random proxy selection.
"""

import os
import random
from typing import Optional
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class ProxyManager:
    """Manages proxy rotation for scraping requests."""
    
    def __init__(self):
        """Initialize proxy manager with proxies from environment."""
        self.proxies = []
        self._load_proxies()
    
    def _load_proxies(self):
        """Load proxies from environment variable or use empty list."""
        proxies_env = os.getenv('PROXIES', '')
        
        if proxies_env:
            self.proxies = [proxy.strip() for proxy in proxies_env.split(',') if proxy.strip()]
            print(f"✓ Loaded {len(self.proxies)} proxies from .env")
        else:
            print("⚠ No proxies configured. Running without proxy rotation.")
    
    def get_random_proxy(self) -> Optional[dict]:
        """
        Returns a random proxy configuration for Playwright.
        
        Returns:
            Optional[dict]: Proxy configuration dict or None if no proxies available
        """
        if not self.proxies:
            return None
        
        proxy_url = random.choice(self.proxies)
        
        # Parse proxy URL
        # Expected format: http://user:pass@host:port or http://host:port
        try:
            if '@' in proxy_url:
                # With authentication
                protocol, rest = proxy_url.split('://')
                auth, server = rest.split('@')
                username, password = auth.split(':')
                
                return {
                    'server': f'{protocol}://{server}',
                    'username': username,
                    'password': password
                }
            else:
                # Without authentication
                return {
                    'server': proxy_url
                }
        except Exception as e:
            print(f"⚠ Error parsing proxy {proxy_url}: {e}")
            return None
    
    def has_proxies(self) -> bool:
        """Check if any proxies are available."""
        return len(self.proxies) > 0


# Global proxy manager instance
proxy_manager = ProxyManager()


def get_random_proxy() -> Optional[dict]:
    """
    Convenience function to get a random proxy.
    
    Returns:
        Optional[dict]: Proxy configuration or None
    """
    return proxy_manager.get_random_proxy()


if __name__ == "__main__":
    # Test the proxy manager
    pm = ProxyManager()
    print(f"\nProxies available: {pm.has_proxies()}")
    
    if pm.has_proxies():
        print("\nSample proxy configurations:")
        for i in range(min(3, len(pm.proxies))):
            print(f"{i+1}. {pm.get_random_proxy()}")
