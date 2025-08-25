#!/usr/bin/env python3
"""
Run the complete JK Rowling tweet scraping workflow
"""

import subprocess
import sys
import os

def run_command(command, description):
    """Run a command and handle errors"""
    print(f"\n{'='*60}")
    print(f"Running: {description}")
    print(f"Command: {command}")
    print(f"{'='*60}")
    
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print("✅ Success!")
        if result.stdout:
            print(result.stdout)
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error: {e}")
        if e.stdout:
            print(f"STDOUT: {e.stdout}")
        if e.stderr:
            print(f"STDERR: {e.stderr}")
        return False

def main():
    print("🚀 Starting JK Rowling Tweet Scraper Workflow")
    
    # Step 1: Test API connection
    if not run_command("python3 test_api.py", "Testing API Connection"):
        print("❌ API test failed. Please check your configuration.")
        sys.exit(1)
    
    # Step 2: Run the scraper
    if not run_command("python3 jk_tweet_scraper.py", "Scraping JK Rowling's Tweets"):
        print("❌ Scraping failed.")
        sys.exit(1)
    
    # Step 3: Find the latest tweet file
    tweet_files = [f for f in os.listdir('.') if f.startswith('jk_rowling_tweets_') and f.endswith('.json')]
    if not tweet_files:
        print("❌ No tweet files found.")
        sys.exit(1)
    
    latest_file = max(tweet_files, key=os.path.getctime)
    print(f"\n📁 Latest tweet file: {latest_file}")
    
    # Step 4: Show a preview of the tweets
    print("\n📊 Showing preview of scraped tweets:")
    run_command("python3 view_tweets.py 3", "Displaying Tweet Preview")
    
    print("\n🎉 Workflow completed successfully!")
    print(f"📄 Tweet data saved to: {latest_file}")
    print("💡 Use 'python3 view_tweets.py [number]' to view more tweets")

if __name__ == "__main__":
    main() 