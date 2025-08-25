#!/usr/bin/env python3
"""
Enhanced JK Rowling Tweet Scraper with Supabase Integration
"""

import requests
import json
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from config import API_KEY, BASE_URL, JK_CHANNEL_ID, DEFAULT_LIMIT, DEFAULT_DAYS_BACK
from supabase_config import create_supabase_client
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class JunkipediaSupabaseScraper:
    def __init__(self, api_key: str = API_KEY):
        self.api_key = api_key
        self.base_url = BASE_URL
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        
        # Initialize Supabase client
        try:
            self.supabase = create_supabase_client()
            print("✅ Supabase connection established")
        except Exception as e:
            print(f"❌ Supabase connection failed: {e}")
            self.supabase = None
    
    def get_posts(self, channel_ids: List[str] = None, limit: int = 100, 
                  since: str = None, until: str = None) -> Dict:
        """
        Fetch posts from Junkipedia API
        
        Args:
            channel_ids: List of channel IDs to filter by
            limit: Maximum number of posts to return (default 100)
            since: Start date in YYYY-MM-DD format
            until: End date in YYYY-MM-DD format
        
        Returns:
            Dictionary containing the API response
        """
        endpoint = f"{self.base_url}/posts"
        params = {
            "limit": limit
        }
        
        if channel_ids:
            params["channel_ids"] = channel_ids
        
        if since:
            params["since"] = since
        
        if until:
            params["until"] = until
        
        try:
            response = requests.get(endpoint, headers=self.headers, params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error fetching posts: {e}")
            return None
    
    def get_jk_rowling_tweets(self, limit: int = DEFAULT_LIMIT, days_back: int = DEFAULT_DAYS_BACK) -> List[Dict]:
        """
        Get JK Rowling's tweets specifically
        
        Args:
            limit: Maximum number of tweets to fetch
            days_back: Number of days back to search
        
        Returns:
            List of tweet dictionaries
        """
        # JK Rowling's channel ID
        jk_channel_id = JK_CHANNEL_ID
        
        # Calculate date range
        until_date = datetime.now().strftime("%Y-%m-%d")
        since_date = (datetime.now() - timedelta(days=days_back)).strftime("%Y-%m-%d")
        
        print(f"Fetching JK Rowling's tweets from {since_date} to {until_date}...")
        
        response = self.get_posts(
            channel_ids=[jk_channel_id],
            limit=limit,
            since=since_date,
            until=until_date
        )
        
        if response and "data" in response:
            return response["data"]
        else:
            print("No data received from API")
            return []
    
    def save_tweets_to_supabase(self, tweets: List[Dict]) -> Dict:
        """
        Save tweets to Supabase database
        
        Args:
            tweets: List of tweet dictionaries
        
        Returns:
            Dictionary with insertion results
        """
        if not self.supabase:
            print("❌ Supabase not available")
            return {'error': 'Supabase not available'}
        
        print(f"📊 Saving {len(tweets)} tweets to Supabase...")
        
        # Filter out tweets that already exist
        new_tweets = []
        for tweet in tweets:
            attributes = tweet.get('attributes', {})
            search_data = attributes.get('search_data_fields', {})
            tweet_id = search_data.get('post_uid')
            
            if tweet_id and not self.supabase.check_tweet_exists(tweet_id):
                new_tweets.append(tweet)
            else:
                print(f"⏭️  Tweet {tweet_id} already exists, skipping")
        
        if not new_tweets:
            print("✅ All tweets already exist in database")
            return {'inserted': 0, 'skipped': len(tweets), 'total': len(tweets)}
        
        # Insert new tweets
        results = self.supabase.insert_tweets_batch(new_tweets)
        
        print(f"📈 Database update complete:")
        print(f"   ✅ Inserted: {results['inserted']}")
        print(f"   ⏭️  Skipped: {results['skipped']}")
        print(f"   ❌ Errors: {results['errors']}")
        
        return results
    
    def save_tweets_to_file(self, tweets: List[Dict], filename: str = None):
        """
        Save tweets to a JSON file (backup)
        
        Args:
            tweets: List of tweet dictionaries
            filename: Output filename (optional)
        """
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"jk_rowling_tweets_{timestamp}.json"
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(tweets, f, indent=2, ensure_ascii=False)
        
        print(f"💾 Saved {len(tweets)} tweets to {filename}")
    
    def print_tweets_summary(self, tweets: List[Dict]):
        """
        Print a summary of the fetched tweets
        
        Args:
            tweets: List of tweet dictionaries
        """
        if not tweets:
            print("No tweets found.")
            return
        
        print(f"\n=== JK Rowling Tweet Summary ===")
        print(f"Total tweets found: {len(tweets)}")
        print("\nRecent tweets:")
        
        for i, tweet in enumerate(tweets[:5], 1):
            attributes = tweet.get('attributes', {})
            search_data = attributes.get('search_data_fields', {})
            
            print(f"\n{i}. Tweet ID: {search_data.get('post_uid', 'N/A')}")
            print(f"   Date: {search_data.get('published_at', 'N/A')}")
            print(f"   Text: {search_data.get('sanitized_text', 'N/A')[:100]}...")
            print(f"   Platform: {search_data.get('platform_name', 'N/A')}")
            print(f"   Engagement: {search_data.get('engagement', 'N/A')}")
    
    def get_database_stats(self) -> Dict:
        """
        Get statistics from the database
        
        Returns:
            Dictionary with database statistics
        """
        if not self.supabase:
            return {'error': 'Supabase not available'}
        
        return self.supabase.get_tweet_stats()
    
    def run_full_scrape(self, limit: int = DEFAULT_LIMIT, days_back: int = DEFAULT_DAYS_BACK):
        """
        Run the complete scraping workflow
        
        Args:
            limit: Maximum number of tweets to fetch
            days_back: Number of days back to search
        """
        print("🚀 Starting JK Rowling Tweet Scraper with Supabase Integration")
        print("=" * 60)
        
        # Fetch tweets
        tweets = self.get_jk_rowling_tweets(limit=limit, days_back=days_back)
        
        if tweets:
            # Print summary
            self.print_tweets_summary(tweets)
            
            # Save to Supabase
            if self.supabase:
                db_results = self.save_tweets_to_supabase(tweets)
                print(f"\n📊 Database Results: {db_results}")
            
            # Save to file as backup
            self.save_tweets_to_file(tweets)
            
            # Show database stats
            if self.supabase:
                stats = self.get_database_stats()
                print(f"\n📈 Database Statistics:")
                print(f"   Total tweets: {stats.get('total_tweets', 0)}")
                print(f"   Total engagement: {stats.get('total_engagement', 0)}")
                print(f"   Total likes: {stats.get('total_likes', 0)}")
                print(f"   Total shares: {stats.get('total_shares', 0)}")
                print(f"   Total comments: {stats.get('total_comments', 0)}")
                print(f"   Total views: {stats.get('total_views', 0)}")
                print(f"   Average engagement: {stats.get('avg_engagement', 0)}")
        else:
            print("No tweets found or error occurred.")

def main():
    # Initialize scraper
    scraper = JunkipediaSupabaseScraper()
    
    # Run the complete scraping workflow
    scraper.run_full_scrape(limit=DEFAULT_LIMIT, days_back=DEFAULT_DAYS_BACK)

if __name__ == "__main__":
    main() 