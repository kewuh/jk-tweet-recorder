#!/usr/bin/env python3
"""
Simple viewer for scraped JK Rowling tweets
"""

import json
import sys
from datetime import datetime

def load_tweets(filename):
    """Load tweets from JSON file"""
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Error: File {filename} not found.")
        return None
    except json.JSONDecodeError:
        print(f"Error: Invalid JSON in {filename}")
        return None

def format_date(date_string):
    """Format date string for display"""
    try:
        dt = datetime.fromisoformat(date_string.replace('Z', '+00:00'))
        return dt.strftime('%Y-%m-%d %H:%M:%S')
    except:
        return date_string

def display_tweets(tweets, limit=10):
    """Display tweets in a readable format"""
    if not tweets:
        print("No tweets to display.")
        return
    
    print(f"\n{'='*80}")
    print(f"JK ROWLING TWEETS - Showing {min(limit, len(tweets))} of {len(tweets)}")
    print(f"{'='*80}\n")
    
    for i, tweet in enumerate(tweets[:limit], 1):
        attributes = tweet.get('attributes', {})
        search_data = attributes.get('search_data_fields', {})
        
        print(f"Tweet #{i}")
        print(f"Date: {format_date(search_data.get('published_at', 'N/A'))}")
        print(f"Text: {search_data.get('sanitized_text', 'N/A')}")
        print(f"Engagement: {search_data.get('engagement', 'N/A')}")
        print(f"Likes: {search_data.get('likes_count', 'N/A')}")
        print(f"Shares: {search_data.get('shares_count', 'N/A')}")
        print(f"Comments: {search_data.get('comments_count', 'N/A')}")
        print(f"Views: {search_data.get('views_count', 'N/A')}")
        
        # Show inner link if available
        inner_link = search_data.get('inner_link')
        if inner_link:
            print(f"Link: {inner_link.get('title', 'N/A')}")
            print(f"URL: {inner_link.get('url', 'N/A')}")
            print(f"Description: {inner_link.get('description', 'N/A')}")
        
        print("-" * 80)

def main():
    # Find the most recent tweet file
    import glob
    import os
    
    tweet_files = glob.glob("jk_rowling_tweets_*.json")
    if not tweet_files:
        print("No tweet files found. Run the scraper first.")
        return
    
    # Get the most recent file
    latest_file = max(tweet_files, key=os.path.getctime)
    print(f"Loading tweets from: {latest_file}")
    
    tweets = load_tweets(latest_file)
    if tweets:
        # Get limit from command line argument
        limit = int(sys.argv[1]) if len(sys.argv) > 1 else 10
        display_tweets(tweets, limit)
    else:
        print("Failed to load tweets.")

if __name__ == "__main__":
    main() 