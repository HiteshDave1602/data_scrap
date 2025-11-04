# Smart Google Maps Scraper - Setup Script
# Run this script to set up the project automatically

Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "  SMART GOOGLE MAPS SCRAPER - SETUP" -ForegroundColor Cyan
Write-Host "========================================`n" -ForegroundColor Cyan

# Check Python installation
Write-Host "Checking Python installation..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✅ $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ Python not found. Please install Python 3.8+ first." -ForegroundColor Red
    Write-Host "   Download from: https://www.python.org/downloads/" -ForegroundColor Yellow
    exit 1
}

# Install Python packages
Write-Host "`nInstalling Python packages..." -ForegroundColor Yellow
Write-Host "This may take a few minutes...`n" -ForegroundColor Gray

try {
    pip install -r requirements.txt
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✅ Python packages installed successfully" -ForegroundColor Green
    } else {
        throw "pip install failed"
    }
} catch {
    Write-Host "❌ Failed to install Python packages" -ForegroundColor Red
    Write-Host "   Try manually: pip install -r requirements.txt" -ForegroundColor Yellow
    exit 1
}

# Install Playwright browsers
Write-Host "`nInstalling Playwright browsers..." -ForegroundColor Yellow
Write-Host "This will download Chromium (~150MB)...`n" -ForegroundColor Gray

try {
    playwright install chromium
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✅ Playwright browsers installed successfully" -ForegroundColor Green
    } else {
        throw "playwright install failed"
    }
} catch {
    Write-Host "❌ Failed to install Playwright browsers" -ForegroundColor Red
    Write-Host "   Try manually: playwright install" -ForegroundColor Yellow
    exit 1
}

# Run installation test
Write-Host "`nRunning installation tests..." -ForegroundColor Yellow

try {
    python test_installation.py
    if ($LASTEXITCODE -eq 0) {
        Write-Host "`n✅ Setup completed successfully!" -ForegroundColor Green
        Write-Host "`nYou can now run the scraper with:" -ForegroundColor Cyan
        Write-Host "  python main.py`n" -ForegroundColor White
    } else {
        Write-Host "`n⚠️  Setup completed with warnings" -ForegroundColor Yellow
        Write-Host "   Check the test results above" -ForegroundColor Gray
    }
} catch {
    Write-Host "⚠️  Could not run tests, but installation may be successful" -ForegroundColor Yellow
    Write-Host "   Try running: python main.py" -ForegroundColor Gray
}

Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "  SETUP COMPLETE" -ForegroundColor Cyan
Write-Host "========================================`n" -ForegroundColor Cyan

Read-Host "Press Enter to exit"
