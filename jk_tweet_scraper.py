#!/usr/bin/env python3
"""
JK Rowling Tweet Scraper using Junkipedia API
"""

import requests
import json
import os
from datetime import datetime
from typing import Dict, List, Optional
from config import API_KEY, BASE_URL, JK_CHANNEL_ID, DEFAULT_LIMIT, DEFAULT_DAYS_BACK

class JunkipediaScraper:
    def __init__(self, api_key: str = API_KEY):
        self.api_key = api_key
        self.base_url = BASE_URL
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
    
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
        from datetime import datetime, timedelta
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
    
    def save_tweets_to_file(self, tweets: List[Dict], filename: str = None):
        """
        Save tweets to a JSON file
        
        Args:
            tweets: List of tweet dictionaries
            filename: Output filename (optional)
        """
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"jk_rowling_tweets_{timestamp}.json"
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(tweets, f, indent=2, ensure_ascii=False)
        
        print(f"Saved {len(tweets)} tweets to {filename}")
    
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
            print(f"\n{i}. Tweet ID: {tweet.get('id', 'N/A')}")
            print(f"   Date: {tweet.get('created_at', 'N/A')}")
            print(f"   Text: {tweet.get('text', 'N/A')[:100]}...")
            print(f"   Platform: {tweet.get('platform', 'N/A')}")
            print(f"   Engagement: {tweet.get('engagement', 'N/A')}")

def main():
    # Initialize scraper
    scraper = JunkipediaScraper()
    
    # Fetch JK Rowling's tweets
    tweets = scraper.get_jk_rowling_tweets(limit=DEFAULT_LIMIT, days_back=DEFAULT_DAYS_BACK)
    
    if tweets:
        # Print summary
        scraper.print_tweets_summary(tweets)
        
        # Save to file
        scraper.save_tweets_to_file(tweets)
        
        # Print full details of first tweet as example
        if tweets:
            print(f"\n=== Full Details of First Tweet ===")
            print(json.dumps(tweets[0], indent=2))
    else:
        print("No tweets found or error occurred.")

if __name__ == "__main__":
    main() 