#!/usr/bin/env python3
"""
Sync tweets to Airtable for manual moderation
"""

import json
import os
from airtable_sync import create_airtable_sync

def load_latest_tweets():
    """Load the most recent tweet file"""
    tweet_files = [f for f in os.listdir('.') if f.startswith('jk_rowling_tweets_') and f.endswith('.json')]
    if not tweet_files:
        return []
    
    latest_file = max(tweet_files, key=os.path.getctime)
    print(f"📁 Loading tweets from: {latest_file}")
    
    try:
        with open(latest_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
            # The file contains a direct array of tweets, not wrapped in a 'data' object
            if isinstance(data, list):
                return data
            else:
                return data.get('data', [])
    except Exception as e:
        print(f"❌ Error loading tweets: {e}")
        return []

def main():
    print("🚀 JK Rowling Tweet to Airtable Sync")
    print("=" * 50)
    
    # Initialize Airtable sync
    airtable = create_airtable_sync()
    
    if not airtable.enabled:
        print("❌ Airtable not configured!")
        print()
        airtable.create_airtable_table()
        return
    
    # Load existing tweets
    print("📁 Loading existing tweets...")
    tweets = load_latest_tweets()
    if not tweets:
        print("❌ No existing tweets found")
        print("💡 Make sure you have tweet files in the current directory")
        return
    
    print(f"📊 Found {len(tweets)} tweets to sync")
    
    # Confirm sync
    confirm = input(f"Sync {len(tweets)} tweets to Airtable? (y/n): ").lower().strip()
    if confirm != 'y':
        print("❌ Sync cancelled")
        return
    
    # Sync tweets to Airtable
    print("🔄 Syncing tweets to Airtable...")
    results = airtable.sync_all_tweets(tweets)
    
    print()
    print("📊 Sync Results:")
    print(f"   Total tweets: {results['total']}")
    print(f"   Synced: {results['synced']}")
    print(f"   Skipped: {results['skipped']}")
    print(f"   Errors: {results['errors']}")
    
    if results['synced'] > 0:
        print()
        print("✅ Sync completed!")
        print("📋 You can now:")
        print("   1. Go to your Airtable base")
        print("   2. Manually mark tweets as transphobic using the checkbox")
        print("   3. Add notes in the 'Transphobic Notes' field")
        print("   4. The public interface will automatically show transphobic indicators")
    else:
        print()
        print("⚠️  No tweets were synced. Check your Airtable configuration.")

if __name__ == '__main__':
    main() 