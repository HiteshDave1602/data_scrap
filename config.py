"""
Configuration file for Smart Google Maps Scraper.
Customize these settings to modify scraper behavior.
"""

# ==============================================================================
# SCRAPING SETTINGS
# ==============================================================================

# Maximum number of results to scrape per query
MAX_RESULTS = 100

# Timeouts (in seconds)
PAGE_LOAD_TIMEOUT = 60  # How long to wait for page to load
ELEMENT_TIMEOUT = 10    # How long to wait for elements to appear
FETCH_TIMEOUT = 10      # How long to wait when fetching websites

# Delays (in seconds) - helps avoid detection
MIN_DELAY = 1.0         # Minimum delay between actions
MAX_DELAY = 3.0         # Maximum delay between actions
SCROLL_DELAY = 1.5      # Delay when scrolling

# ==============================================================================
# BROWSER SETTINGS
# ==============================================================================

# Run browser in headless mode (no visible window)
HEADLESS = True

# Browser window size
VIEWPORT_WIDTH = 1920
VIEWPORT_HEIGHT = 1080

# Locale
BROWSER_LOCALE = 'en-US'

# ==============================================================================
# ENRICHMENT SETTINGS
# ==============================================================================

# Enable/disable enrichment features
ENABLE_EMAIL_EXTRACTION = True
ENABLE_INSTAGRAM_EXTRACTION = True
ENABLE_FACEBOOK_EXTRACTION = True

# Retry settings for failed enrichment attempts
ENRICHMENT_MAX_RETRIES = 2
ENRICHMENT_RETRY_DELAY = 1.0

# ==============================================================================
# OUTPUT SETTINGS
# ==============================================================================

# Output directory
OUTPUT_DIR = 'output'

# CSV encoding (use 'utf-8-sig' for Excel compatibility)
CSV_ENCODING = 'utf-8-sig'

# Save intermediate results every N businesses
SAVE_INTERVAL = 10

# ==============================================================================
# PROXY SETTINGS
# ==============================================================================

# Enable proxy rotation
ENABLE_PROXY_ROTATION = True

# Rotate proxy after scraping this many businesses (prevents IP blocks)
# Recommended: 50-100 for Google Maps to avoid detection
PROXY_ROTATION_INTERVAL = 75

# Proxy format: http://user:pass@host:port or http://host:port
# Add proxies in .env file: PROXIES=proxy1,proxy2,proxy3

# ==============================================================================
# USER AGENT SETTINGS
# ==============================================================================

# Enable user-agent rotation
ENABLE_USER_AGENT_ROTATION = True

# ==============================================================================
# ADVANCED SETTINGS
# ==============================================================================

# Maximum scroll attempts when loading results
MAX_SCROLL_ATTEMPTS = 20

# Enable stealth mode (hides automation indicators)
ENABLE_STEALTH_MODE = True

# Log level: DEBUG, INFO, WARNING, ERROR
LOG_LEVEL = 'INFO'

# Enable colored console output
ENABLE_COLOR_LOGGING = True

# ==============================================================================
# EMAIL EXTRACTION PATTERNS
# ==============================================================================

# Domains to exclude from email results (common false positives)
EMAIL_EXCLUDE_DOMAINS = [
    'example.com',
    'domain.com',
    'yoursite.com',
    'sentry.io',
    'w3.org',
    'schema.org',
    'google.com',
    'facebook.com',
    'wixpress.com',
    'squarespace.com'
]

# ==============================================================================
# SOCIAL MEDIA PATTERNS
# ==============================================================================

# URLs to skip when extracting social media links
SOCIAL_SKIP_PATTERNS = [
    'facebook.com/sharer',
    'facebook.com/plugins',
    'facebook.com/dialog',
    'facebook.com/tr',
    'instagram.com/accounts',
    'instagram.com/explore'
]
