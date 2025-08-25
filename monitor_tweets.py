#!/usr/bin/env python3
"""
Continuous JK Rowling Tweet Monitor with Supabase Storage
"""

import time
import schedule
import signal
import sys
from datetime import datetime, timedelta
from jk_tweet_scraper_supabase import JunkipediaSupabaseScraper
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class TweetMonitor:
    def __init__(self, interval_minutes=30):
        self.interval_minutes = interval_minutes
        self.scraper = JunkipediaSupabaseScraper()
        self.running = True
        
        # Set up signal handlers for graceful shutdown
        signal.signal(signal.SIGINT, self.signal_handler)
        signal.signal(signal.SIGTERM, self.signal_handler)
    
    def signal_handler(self, signum, frame):
        """Handle shutdown signals gracefully"""
        print(f"\n🛑 Received signal {signum}, shutting down gracefully...")
        self.running = False
    
    def scrape_and_store(self):
        """Scrape tweets and store them in Supabase"""
        try:
            print(f"\n🔄 [{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Starting tweet scrape...")
            
            # Scrape tweets from the last 7 days
            tweets = self.scraper.get_jk_rowling_tweets(limit=100, days_back=7)
            
            if tweets:
                print(f"📊 Found {len(tweets)} tweets")
                
                # Store in Supabase
                if self.scraper.supabase:
                    results = self.scraper.save_tweets_to_supabase(tweets)
                    print(f"💾 Database results: {results}")
                
                # Get current stats
                if self.scraper.supabase:
                    stats = self.scraper.get_database_stats()
                    print(f"📈 Current database stats:")
                    print(f"   Total tweets: {stats.get('total_tweets', 0)}")
                    print(f"   Total engagement: {stats.get('total_engagement', 0)}")
            else:
                print("ℹ️  No new tweets found")
                
        except Exception as e:
            print(f"❌ Error during scrape: {e}")
    
    def run_continuous(self):
        """Run the monitor continuously"""
        print("🚀 Starting JK Rowling Tweet Monitor")
        print(f"⏰ Monitoring interval: {self.interval_minutes} minutes")
        print("🛑 Press Ctrl+C to stop")
        print("=" * 60)
        
        # Run initial scrape
        self.scrape_and_store()
        
        # Schedule regular scrapes
        schedule.every(self.interval_minutes).minutes.do(self.scrape_and_store)
        
        # Main loop
        while self.running:
            try:
                schedule.run_pending()
                time.sleep(60)  # Check every minute
            except KeyboardInterrupt:
                print("\n🛑 Keyboard interrupt received, shutting down...")
                break
            except Exception as e:
                print(f"❌ Error in main loop: {e}")
                time.sleep(60)  # Wait before retrying
        
        print("👋 Monitor stopped")

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='JK Rowling Tweet Monitor')
    parser.add_argument('--interval', type=int, default=30, 
                       help='Monitoring interval in minutes (default: 30)')
    parser.add_argument('--once', action='store_true',
                       help='Run once and exit (no continuous monitoring)')
    
    args = parser.parse_args()
    
    monitor = TweetMonitor(interval_minutes=args.interval)
    
    if args.once:
        print("🔄 Running single scrape...")
        monitor.scrape_and_store()
    else:
        monitor.run_continuous()

if __name__ == "__main__":
    main() 