#!/usr/bin/env python3
"""
Flask web application for viewing JK Rowling's tweets
"""

from flask import Flask, render_template, jsonify, request
import json
import os
from datetime import datetime
from config import JK_CHANNEL_ID
from supabase_config import create_supabase_client
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__)

def load_latest_tweets():
    """Load tweets from Supabase database"""
    try:
        supabase = create_supabase_client()
        return supabase.get_recent_tweets(limit=100)  # Get more tweets for processing
    except Exception as e:
        print(f"Error loading tweets from Supabase: {e}")
        # Fallback to file-based loading
        tweet_files = [f for f in os.listdir('.') if f.startswith('jk_rowling_tweets_') and f.endswith('.json')]
        if not tweet_files:
            return []
        
        latest_file = max(tweet_files, key=os.path.getctime)
        
        try:
            with open(latest_file, 'r', encoding='utf-8') as f:
                tweets = json.load(f)
            return tweets
        except Exception as e2:
            print(f"Error loading tweets from file: {e2}")
            return []

def check_supabase_status(tweet_id):
    """Check if a tweet exists in Supabase"""
    try:
        supabase = create_supabase_client()
        return supabase.check_tweet_exists(tweet_id)
    except Exception as e:
        print(f"Error checking Supabase status: {e}")
        return False

def format_date(date_string):
    """Format date string for display"""
    try:
        dt = datetime.fromisoformat(date_string.replace('Z', '+00:00'))
        return dt.strftime('%B %d, %Y at %I:%M %p')
    except:
        return date_string

def format_number(num):
    """Format numbers with K, M suffixes"""
    if num is None:
        return "0"
    
    if num >= 1000000:
        return f"{num/1000000:.1f}M"
    elif num >= 1000:
        return f"{num/1000:.1f}K"
    else:
        return str(num)

@app.route('/')
def index():
    """Main page"""
    return render_template('index.html')

@app.route('/api/tweets')
def get_tweets():
    """API endpoint to get tweets"""
    limit = request.args.get('limit', 20, type=int)
    
    print(f"🔍 get_tweets called with limit={limit}")
    
    try:
        # Use Supabase for tweets and moderation
        supabase = create_supabase_client()
        tweets = supabase.get_recent_tweets(limit=limit)
        print(f"🔍 Supabase returned {len(tweets)} tweets")
        
        if tweets:
            print(f"🔍 Using Supabase path with moderation")
            processed_tweets = []
            for tweet in tweets:
                processed_tweet = {
                    'id': tweet.get('id'),
                    'date': format_date(tweet.get('published_at')),
                    'text': tweet.get('sanitized_text', ''),
                    'engagement': tweet.get('engagement', 0),
                    'likes': tweet.get('likes_count', 0),
                    'shares': tweet.get('shares_count', 0),
                    'comments': tweet.get('comments_count', 0),
                    'views': tweet.get('views_count', 0),
                    'url': tweet.get('url', ''),
                    'link': None,
                    'is_transphobic': tweet.get('is_transphobic', False),
                    'transphobic_notes': tweet.get('transphobic_notes', ''),
                    'supabase_status': 'Supabase'
                }
                
                # Add link information if available
                if tweet.get('link_title') or tweet.get('link_url'):
                    processed_tweet['link'] = {
                        'title': tweet.get('link_title'),
                        'url': tweet.get('link_url'),
                        'description': tweet.get('link_description'),
                        'image': tweet.get('link_image')
                    }
                
                processed_tweets.append(processed_tweet)
    except Exception as e:
        print(f"❌ Error in get_tweets: {e}")
        import traceback
        traceback.print_exc()
        # Fallback to file-based tweets
        tweets = load_latest_tweets()
        if not tweets:
            return jsonify({'error': 'No tweets available'})
        
        processed_tweets = []
        for tweet in tweets[:limit]:
            if 'attributes' in tweet:
                # File-based format
                attributes = tweet.get('attributes', {})
                search_data = attributes.get('search_data_fields', {})
                
                processed_tweet = {
                    'id': len(processed_tweets) + 1,
                    'date': format_date(attributes.get('published_at')),
                    'text': search_data.get('full_text', ''),
                    'engagement': attributes.get('engagement_data', {}).get('like_count', 0) + 
                                attributes.get('engagement_data', {}).get('reply_count', 0) + 
                                attributes.get('engagement_data', {}).get('retweet_count', 0),
                    'likes': attributes.get('engagement_data', {}).get('like_count', 0),
                    'shares': attributes.get('engagement_data', {}).get('retweet_count', 0),
                    'comments': attributes.get('engagement_data', {}).get('reply_count', 0),
                    'views': attributes.get('engagement_data', {}).get('view_count', 0),
                    'url': attributes.get('url', ''),
                    'link': None,
                    'is_transphobic': False,
                    'transphobic_notes': '',
                    'supabase_status': 'Error'
                }
                
                processed_tweets.append(processed_tweet)
    
    # Get last updated time
    tweet_files = [f for f in os.listdir('.') if f.startswith('jk_rowling_tweets_') and f.endswith('.json')]
    last_updated = None
    if tweet_files:
        latest_file = max(tweet_files, key=os.path.getctime)
        last_updated = datetime.fromtimestamp(os.path.getctime(latest_file)).strftime('%B %d, %Y at %I:%M %p')
    
    return jsonify({
        'tweets': processed_tweets,
        'count': len(processed_tweets),
        'total_available': len(tweets),
        'last_updated': last_updated
    })

@app.route('/api/stats')
def get_stats():
    """API endpoint to get statistics"""
    try:
        supabase = create_supabase_client()
        stats = supabase.get_tweet_stats()
        return jsonify(stats)
    except Exception as e:
        print(f"Error getting stats from Supabase: {e}")
        # Fallback to file-based stats
        tweets = load_latest_tweets()
        
        if not tweets:
            return jsonify({'error': 'No tweets available'})
        
        total_engagement = 0
        total_likes = 0
        total_shares = 0
        total_comments = 0
        total_views = 0
        
        for tweet in tweets:
            if 'attributes' in tweet:
                search_data = tweet.get('attributes', {}).get('search_data_fields', {})
                total_engagement += search_data.get('engagement', 0)
                total_likes += search_data.get('likes_count', 0)
                total_shares += search_data.get('shares_count', 0)
                total_comments += search_data.get('comments_count', 0)
                total_views += search_data.get('views_count', 0)
            else:
                total_engagement += tweet.get('engagement', 0)
                total_likes += tweet.get('likes_count', 0)
                total_shares += tweet.get('shares_count', 0)
                total_comments += tweet.get('comments_count', 0)
                total_views += tweet.get('views_count', 0)
        
        return jsonify({
            'total_tweets': len(tweets),
            'total_engagement': format_number(total_engagement),
            'total_likes': format_number(total_likes),
            'total_shares': format_number(total_shares),
            'total_comments': format_number(total_comments),
            'total_views': format_number(total_views),
            'avg_engagement': format_number(total_engagement // len(tweets)) if tweets else "0"
        })

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=8080) 