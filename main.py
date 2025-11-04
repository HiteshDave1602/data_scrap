"""
Main orchestrator for Google Maps business scraper.
Combines Playwright scraping with ScrapeGraphAI enrichment.
"""

import asyncio
import os
import pandas as pd
from typing import List, Set
from datetime import datetime

from playwright_scraper import scrape_google_maps
from scrapegraph_enricher import enrich_business_data
from utils.helpers import log


class SmartScraper:
    """Main scraper orchestrator."""
    
    def __init__(self, output_dir: str = "output"):
        """
        Initialize the smart scraper.
        
        Args:
            output_dir: Directory to save output files
        """
        self.output_dir = output_dir
        self._ensure_output_dir()
    
    def _ensure_output_dir(self):
        """Create output directory if it doesn't exist."""
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)
            log(f"Created output directory: {self.output_dir}")
    
    def _load_existing_businesses(self, keyword: str, location: str) -> tuple:
        """
        Load existing businesses from CSV to avoid duplicates.
        
        Args:
            keyword: Search keyword
            location: Search location
            
        Returns:
            Tuple of (existing DataFrame, set of business identifiers)
        """
        # Try to load the latest data.csv
        latest_filepath = os.path.join(self.output_dir, "data.csv")
        
        if os.path.exists(latest_filepath):
            try:
                df = pd.read_csv(latest_filepath, encoding='utf-8-sig')
                # Create unique identifiers (name + address combo)
                existing_ids = set()
                for _, row in df.iterrows():
                    # Use name + address as unique identifier
                    identifier = f"{row.get('name', '').strip()}|{row.get('address', '').strip()}"
                    existing_ids.add(identifier.lower())
                
                log(f"📂 Loaded {len(df)} existing businesses from {latest_filepath}")
                return df, existing_ids
            except Exception as e:
                log(f"Could not load existing data: {e}", "WARNING")
                return pd.DataFrame(), set()
        else:
            log("No existing data found. Starting fresh.")
            return pd.DataFrame(), set()
    
    def _filter_new_businesses(self, businesses: List[dict], existing_ids: Set[str]) -> List[dict]:
        """
        Filter out businesses that already exist.
        
        Args:
            businesses: List of scraped business dictionaries
            existing_ids: Set of existing business identifiers
            
        Returns:
            List of new businesses only
        """
        new_businesses = []
        duplicates = 0
        
        for business in businesses:
            identifier = f"{business.get('name', '').strip()}|{business.get('address', '').strip()}"
            
            if identifier.lower() not in existing_ids:
                new_businesses.append(business)
            else:
                duplicates += 1
        
        if duplicates > 0:
            log(f"⚠️  Skipped {duplicates} duplicate businesses")
        
        return new_businesses
    
    async def run(self, keyword: str, location: str, max_results: int = 50, append_mode: bool = True, enable_web_search: bool = True, save_intermediate: bool = False, keep_runs: int = 5, chunk_size: int = 100):
        """
        Run the complete scraping and enrichment process.
        
        Args:
            keyword: Search keyword
            location: Search location
            max_results: Maximum number of results to scrape
            append_mode: If True, append new results to existing data
            enable_web_search: If True, perform web search for missing data (may get rate-limited)
            save_intermediate: If True, save intermediate files after Playwright scraping
            keep_runs: Number of timestamped runs to keep (older ones deleted)
            chunk_size: Process/enrich this many businesses at a time (helps scale to thousands)
        """
        print("\n" + "="*70)
        print(" 🚀 SMART GOOGLE MAPS SCRAPER".center(70))
        print("="*70 + "\n")
        
        log(f"Search Query: '{keyword}' in '{location}'")
        log(f"Max Results: {max_results}")
        log(f"Mode: {'Append (skip duplicates)' if append_mode else 'Fresh scrape'}")
        log(f"Web Search: {'Enabled' if enable_web_search else 'Disabled (website scraping only)'}")
        log(f"Save intermediate files: {'Yes' if save_intermediate else 'No'}; Keep runs: {keep_runs}")
        print()
        
        # Load existing data if in append mode
        existing_df = pd.DataFrame()
        existing_ids = set()
        
        if append_mode:
            existing_df, existing_ids = self._load_existing_businesses(keyword, location)
            print()
        
        # Step 1: Scrape with Playwright
        print("┌─────────────────────────────────────────────────────────────────┐")
        print("│ STEP 1: Scraping Google Maps with Playwright                   │")
        print("└─────────────────────────────────────────────────────────────────┘\n")
        
        try:
            businesses = await scrape_google_maps(keyword, location, max_results)
            
            if not businesses:
                log("No businesses found. Exiting.", "WARNING")
                return
            
            log(f"✓ Fetched {len(businesses)} businesses from Google Maps", "SUCCESS")
            
            # Filter out duplicates
            if append_mode and existing_ids:
                new_businesses = self._filter_new_businesses(businesses, existing_ids)
                
                if not new_businesses:
                    log("⚠️  No new businesses found. All results already exist.", "WARNING")
                    print()
                    self._print_existing_summary(existing_df)
                    return
                
                log(f"✓ Found {len(new_businesses)} NEW businesses (filtered {len(businesses) - len(new_businesses)} duplicates)", "SUCCESS")
                businesses = new_businesses
            
            # Save intermediate results (optional)
            if save_intermediate:
                self._save_intermediate(businesses, keyword, location)
            
        except Exception as e:
            log(f"Failed to scrape Google Maps: {str(e)}", "ERROR")
            return
        
        print()
        
        # Step 2: Enrich with ScrapeGraphAI (chunked for scalability)
        print("┌─────────────────────────────────────────────────────────────────┐")
        print("│ STEP 2: Extracting emails and socials with Web Scraping        │")
        print("└─────────────────────────────────────────────────────────────────┘\n")
        
        all_enriched = []
        total = len(businesses)
        log(f"Processing {total} businesses in chunks of {chunk_size}")
        
        for i in range(0, total, chunk_size):
            chunk = businesses[i:i + chunk_size]
            chunk_num = (i // chunk_size) + 1
            total_chunks = (total + chunk_size - 1) // chunk_size
            
            log(f"[Chunk {chunk_num}/{total_chunks}] Processing businesses {i+1}-{min(i+chunk_size, total)}")
            
            try:
                enriched_chunk = await enrich_business_data(chunk, enable_web_search=enable_web_search)
                log(f"✓ Chunk {chunk_num} enrichment complete", "SUCCESS")
            except Exception as e:
                log(f"Chunk {chunk_num} enrichment failed: {str(e)}", "ERROR")
                enriched_chunk = chunk  # Use unenriched data as fallback
            
            # Immediately append to disk to avoid memory issues with large datasets
            self._append_chunk_to_data(enriched_chunk, keyword, location)
            all_enriched.extend(enriched_chunk)
            
            # Small delay between chunks to be polite
            if i + chunk_size < total:
                import random
                import time
                delay = random.uniform(1.0, 2.0)
                log(f"Waiting {delay:.1f}s before next chunk...")
                time.sleep(delay)
        
        log(f"✓ All {total} businesses enriched and saved", "SUCCESS")
        
        print()
        
        # Step 3: Save final results
        print("┌─────────────────────────────────────────────────────────────────┐")
        print("│ STEP 3: Saving Results                                         │")
        print("└─────────────────────────────────────────────────────────────────┘\n")
        
        output_path = self._save_final_results(
            all_enriched, 
            keyword, 
            location, 
            existing_df if append_mode else None
        )

        # Optional cleanup of old timestamped run files (keeps latest `keep_runs`)
        try:
            if keep_runs and keep_runs > 0:
                self._cleanup_old_runs(keyword, location, keep_runs)
        except Exception as e:
            log(f"Failed to cleanup old runs: {e}", "WARNING")
        
        print()
        print("="*70)
        print(" ✅ SCRAPING COMPLETE!".center(70))
        print("="*70)
        
        if append_mode and not existing_df.empty:
            print(f"\n📊 New businesses scraped: {len(all_enriched)}")
            print(f"📊 Total businesses in database: {len(existing_df) + len(all_enriched)}")
        else:
            print(f"\n📊 Total businesses scraped: {len(all_enriched)}")
        
        print(f"📁 Results saved to: {output_path}")
        
        # Print summary statistics
        self._print_summary(all_enriched)
        
        print()
    
    def _save_intermediate(self, businesses: List[dict], keyword: str, location: str):
        """
        Save intermediate results after Playwright scraping.
        
        Args:
            businesses: List of business dictionaries
            keyword: Search keyword
            location: Search location
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"intermediate_{keyword}_{location}_{timestamp}.csv".replace(" ", "_")
        filepath = os.path.join(self.output_dir, filename)
        
        df = pd.DataFrame(businesses)
        df.to_csv(filepath, index=False, encoding='utf-8-sig')
        log(f"Saved intermediate results to {filepath}")
    
    def _append_chunk_to_data(self, businesses_chunk: List[dict], keyword: str, location: str):
        """
        Append a chunk of enriched businesses to data.csv immediately.
        Also saves a timestamped chunk file for traceability.
        
        Args:
            businesses_chunk: List of enriched business dictionaries
            keyword: Search keyword
            location: Search location
        """
        if not businesses_chunk:
            return
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        latest_filepath = os.path.join(self.output_dir, "data.csv")
        chunk_filename = f"{keyword}_{location}_{timestamp}_chunk.csv".replace(" ", "_")
        chunk_path = os.path.join(self.output_dir, chunk_filename)
        
        columns_order = ['name', 'address', 'phone', 'website', 'email', 'instagram', 'facebook']
        df_chunk = pd.DataFrame(businesses_chunk)
        
        # Ensure all required columns exist
        for col in columns_order:
            if col not in df_chunk.columns:
                df_chunk[col] = None
        df_chunk = df_chunk[columns_order]
        
        # Append to master data.csv
        if os.path.exists(latest_filepath):
            df_chunk.to_csv(latest_filepath, mode='a', header=False, index=False, encoding='utf-8-sig')
        else:
            df_chunk.to_csv(latest_filepath, index=False, encoding='utf-8-sig')
        
        # Save chunk file for traceability
        df_chunk.to_csv(chunk_path, index=False, encoding='utf-8-sig')
        log(f"Appended {len(df_chunk)} rows to {latest_filepath} (chunk saved: {chunk_filename})")
    
    def _save_final_results(self, businesses: List[dict], keyword: str, location: str, existing_df: pd.DataFrame = None) -> str:
        """
        Save final enriched results. If existing_df is provided, append to it.
        
        Args:
            businesses: List of enriched business dictionaries
            keyword: Search keyword
            location: Search location
            existing_df: Existing DataFrame to append to (optional)
        
        Returns:
            Path to saved file
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{keyword}_{location}_{timestamp}.csv".replace(" ", "_")
        filepath = os.path.join(self.output_dir, filename)
        
        # Also save as data.csv (latest)
        latest_filepath = os.path.join(self.output_dir, "data.csv")
        
        # Create DataFrame from new businesses
        new_df = pd.DataFrame(businesses)
        
        # Reorder columns
        columns_order = ['name', 'address', 'phone', 'website', 'email', 'instagram', 'facebook']
        new_df = new_df[columns_order]
        
        # Append to existing data if provided
        if existing_df is not None and not existing_df.empty:
            # Ensure existing df has same columns
            for col in columns_order:
                if col not in existing_df.columns:
                    existing_df[col] = None
            
            combined_df = pd.concat([existing_df, new_df], ignore_index=True)
            log(f"📊 Combined {len(existing_df)} existing + {len(new_df)} new = {len(combined_df)} total businesses")
        else:
            combined_df = new_df
        
        # Save timestamped file (only new data)
        new_df.to_csv(filepath, index=False, encoding='utf-8-sig')
        log(f"Saved new results to {filepath}")
        
        # Save latest file (combined data)
        combined_df.to_csv(latest_filepath, index=False, encoding='utf-8-sig')
        log(f"Saved combined results to {latest_filepath}")
        
        return filepath

    def _cleanup_old_runs(self, keyword: str, location: str, keep: int = 5):
        """
        Remove older timestamped CSV files for the given keyword+location, keeping the newest `keep` files.

        Args:
            keyword: Search keyword used in filename
            location: Search location used in filename
            keep: Number of recent files to keep (default 5)
        """
        try:
            prefix = f"{keyword}_{location}_".replace(' ', '_')
            files = []
            for f in os.listdir(self.output_dir):
                if f == 'data.csv':
                    continue
                if f.startswith(prefix) and f.endswith('.csv'):
                    path = os.path.join(self.output_dir, f)
                    files.append((path, os.path.getmtime(path)))

            # Sort by modified time desc (newest first)
            files.sort(key=lambda x: x[1], reverse=True)

            # Keep the newest `keep` files; delete the rest
            to_delete = files[keep:]
            for path, _ in to_delete:
                try:
                    os.remove(path)
                    log(f"Removed old run file: {path}")
                except Exception:
                    continue
        except Exception as e:
            log(f"Error during cleanup_old_runs: {e}", "WARNING")
    
    def _print_summary(self, businesses: List[dict]):
        """
        Print summary statistics.
        
        Args:
            businesses: List of business dictionaries
        """
        total = len(businesses)
        with_website = sum(1 for b in businesses if b.get('website'))
        with_email = sum(1 for b in businesses if b.get('email'))
        with_instagram = sum(1 for b in businesses if b.get('instagram'))
        with_facebook = sum(1 for b in businesses if b.get('facebook'))
        
        print("\n📈 Summary (New Businesses):")
        print(f"   • Total businesses: {total}")
        print(f"   • With website: {with_website} ({with_website/total*100:.1f}%)")
        print(f"   • With email: {with_email} ({with_email/total*100:.1f}%)")
        print(f"   • With Instagram: {with_instagram} ({with_instagram/total*100:.1f}%)")
        print(f"   • With Facebook: {with_facebook} ({with_facebook/total*100:.1f}%)")
    
    def _print_existing_summary(self, df: pd.DataFrame):
        """Print summary of existing data."""
        total = len(df)
        print(f"\n📈 Existing Database Summary:")
        print(f"   • Total businesses: {total}")
        print(f"   • No new data to add")


async def main():
    """Main entry point."""
    print("\n" + "="*70)
    print(" 🗺️  GOOGLE MAPS BUSINESS SCRAPER".center(70))
    print("="*70 + "\n")
    
    # Get user input
    keyword = input("🔍 Enter search keyword (e.g., 'restaurants', 'dentists'): ").strip()
    location = input("📍 Enter location (e.g., 'New York', 'Los Angeles'): ").strip()
    
    # Optional: max results
    max_results_input = input("📊 Max results to scrape (default: 50, press Enter to use default): ").strip()
    
    if max_results_input and max_results_input.isdigit():
        max_results = int(max_results_input)
    else:
        max_results = 50
    
    # Ask about append mode
    append_input = input("📝 Append to existing data? (y/n, default: y): ").strip().lower()
    append_mode = append_input != 'n'
    
    # Ask about web search
    web_search_input = input("🌐 Enable web search for missing data? (y/n, default: n - recommended to avoid rate limits): ").strip().lower()
    enable_web_search = web_search_input == 'y'

    # Ask about saving intermediate files and retention
    save_intermediate_input = input("💾 Save intermediate files? (y/n, default: n): ").strip().lower()
    save_intermediate = save_intermediate_input == 'y'
    keep_runs_input = input("🧹 How many timestamped runs to keep? (default: 5): ").strip()
    try:
        keep_runs = int(keep_runs_input) if keep_runs_input and keep_runs_input.isdigit() else 5
    except Exception:
        keep_runs = 5
    
    # Ask about chunk size for large datasets
    chunk_size_input = input("📦 Chunk size for processing (default: 100, recommended for 1000+ results): ").strip()
    try:
        chunk_size = int(chunk_size_input) if chunk_size_input and chunk_size_input.isdigit() else 100
    except Exception:
        chunk_size = 100
    
    if not keyword or not location:
        print("\n❌ Error: Both keyword and location are required!")
        return
    
    # Run scraper
    scraper = SmartScraper()
    await scraper.run(keyword, location, max_results, append_mode, enable_web_search, save_intermediate, keep_runs, chunk_size)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n⚠️  Scraping interrupted by user")
    except Exception as e:
        print(f"\n\n❌ Fatal error: {str(e)}")
        import traceback
        traceback.print_exc()
