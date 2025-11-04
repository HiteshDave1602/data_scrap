"""
Test script to verify installation and dependencies.
Run this to check if everything is set up correctly.
"""

import sys
import importlib

def test_imports():
    """Test if all required packages are installed."""
    print("Testing imports...\n")
    
    required_packages = [
        ('playwright', 'Playwright'),
        ('pandas', 'Pandas'),
        ('dotenv', 'python-dotenv'),
        ('aiohttp', 'aiohttp'),
        ('bs4', 'BeautifulSoup4'),
    ]
    
    failed = []
    passed = []
    
    for package, name in required_packages:
        try:
            importlib.import_module(package)
            print(f"✅ {name}")
            passed.append(name)
        except ImportError:
            print(f"❌ {name} - NOT INSTALLED")
            failed.append(name)
    
    print(f"\n{'='*50}")
    print(f"Results: {len(passed)}/{len(required_packages)} packages available")
    
    if failed:
        print(f"\n⚠️  Missing packages: {', '.join(failed)}")
        print("\nTo install, run:")
        print("  pip install -r requirements.txt")
        return False
    else:
        print("\n✅ All packages installed successfully!")
        return True


def test_playwright_browsers():
    """Check if Playwright browsers are installed."""
    print(f"\n{'='*50}")
    print("Testing Playwright browsers...\n")
    
    try:
        import subprocess
        result = subprocess.run(
            ['playwright', 'install', '--dry-run'],
            capture_output=True,
            text=True
        )
        
        if 'chromium' in result.stdout.lower() or 'up to date' in result.stdout.lower():
            print("✅ Playwright browsers appear to be installed")
            return True
        else:
            print("⚠️  Playwright browsers may not be installed")
            print("\nTo install, run:")
            print("  playwright install")
            return False
            
    except Exception as e:
        print(f"⚠️  Could not verify Playwright installation: {e}")
        print("\nTo install Playwright browsers, run:")
        print("  playwright install")
        return False


def test_project_structure():
    """Verify project structure."""
    print(f"\n{'='*50}")
    print("Testing project structure...\n")
    
    import os
    
    required_files = [
        'main.py',
        'playwright_scraper.py',
        'scrapegraph_enricher.py',
        'utils/proxy_manager.py',
        'utils/user_agents.py',
        'utils/helpers.py',
        'requirements.txt',
        '.env'
    ]
    
    required_dirs = [
        'utils',
        'output'
    ]
    
    all_good = True
    
    for file in required_files:
        if os.path.exists(file):
            print(f"✅ {file}")
        else:
            print(f"❌ {file} - MISSING")
            all_good = False
    
    for dir in required_dirs:
        if os.path.isdir(dir):
            print(f"✅ {dir}/")
        else:
            print(f"❌ {dir}/ - MISSING")
            all_good = False
    
    return all_good


def test_utils_modules():
    """Test if utility modules can be imported."""
    print(f"\n{'='*50}")
    print("Testing utility modules...\n")
    
    try:
        from utils.helpers import log, retry
        print("✅ utils.helpers")
        
        from utils.proxy_manager import get_random_proxy
        print("✅ utils.proxy_manager")
        
        from utils.user_agents import get_random_user_agent
        print("✅ utils.user_agents")
        
        # Test functions
        print("\nTesting utility functions:")
        log("Test log message")
        ua = get_random_user_agent()
        print(f"Sample user agent: {ua[:50]}...")
        
        return True
    except Exception as e:
        print(f"❌ Error importing utilities: {e}")
        return False


def main():
    """Run all tests."""
    print("\n" + "="*60)
    print(" 🧪 TESTING INSTALLATION".center(60))
    print("="*60 + "\n")
    
    results = []
    
    # Test imports
    results.append(test_imports())
    
    # Test Playwright
    results.append(test_playwright_browsers())
    
    # Test project structure
    results.append(test_project_structure())
    
    # Test utility modules
    results.append(test_utils_modules())
    
    # Final summary
    print("\n" + "="*60)
    print(" 📊 TEST SUMMARY".center(60))
    print("="*60 + "\n")
    
    if all(results):
        print("✅ All tests passed! You're ready to start scraping!")
        print("\nNext steps:")
        print("1. (Optional) Add proxies to .env file")
        print("2. Run: python main.py")
        print("3. Enter your search keyword and location")
        print("\nHappy scraping! 🚀")
        return 0
    else:
        print("⚠️  Some tests failed. Please fix the issues above.")
        print("\nCommon fixes:")
        print("1. Install dependencies: pip install -r requirements.txt")
        print("2. Install Playwright: playwright install")
        print("3. Check that all project files are present")
        return 1


if __name__ == "__main__":
    sys.exit(main())
