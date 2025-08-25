#!/usr/bin/env python3
"""
Supabase configuration and database utilities for JK Rowling tweet storage
"""

import os
from supabase import create_client, Client
from datetime import datetime
from typing import Dict, List, Optional
import json

class SupabaseManager:
    def __init__(self):
        self.supabase_url = os.getenv('SUPABASE_URL')
        self.supabase_key = os.getenv('SUPABASE_ANON_KEY')
        
        if not self.supabase_url or not self.supabase_key:
            raise ValueError("SUPABASE_URL and SUPABASE_ANON_KEY must be set in environment variables")
        
        self.client: Client = create_client(self.supabase_url, self.supabase_key)
    
    def create_tables(self):
        """Create the necessary tables if they don't exist"""
        # Note: In Supabase, tables are typically created via SQL in the dashboard
        # This is just a reference for the table structure
        print("Tables should be created in Supabase dashboard with the following structure:")
        print("""
        -- tweets table
        CREATE TABLE tweets (
            id SERIAL PRIMARY KEY,
            tweet_id VARCHAR(255) UNIQUE NOT NULL,
            jk_post_id VARCHAR(255),
            url TEXT,
            published_at TIMESTAMP WITH TIME ZONE,
            created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
            text TEXT,
            sanitized_text TEXT,
            engagement INTEGER DEFAULT 0,
            likes_count INTEGER DEFAULT 0,
            shares_count INTEGER DEFAULT 0,
            comments_count INTEGER DEFAULT 0,
            views_count INTEGER DEFAULT 0,
            language_code VARCHAR(10),
            platform_name VARCHAR(50),
            link_title TEXT,
            link_url TEXT,
            link_description TEXT,
            link_image TEXT,
            is_transphobic BOOLEAN DEFAULT FALSE,
            transphobic_notes TEXT,
            marked_by VARCHAR(255),
            marked_at TIMESTAMP WITH TIME ZONE,
            raw_data JSONB
        );
        
        -- Create index for faster queries
        CREATE INDEX idx_tweets_published_at ON tweets(published_at);
        CREATE INDEX idx_tweets_engagement ON tweets(engagement);
        """)
    
    def insert_tweet(self, tweet_data: Dict) -> bool:
        """Insert a single tweet into the database"""
        try:
            # Extract data from the tweet structure
            attributes = tweet_data.get('attributes', {})
            search_data = attributes.get('search_data_fields', {})
            
            # Prepare tweet data for insertion
            tweet_record = {
                'tweet_id': search_data.get('post_uid'),
                'jk_post_id': tweet_data.get('id'),
                'url': search_data.get('url'),
                'published_at': search_data.get('published_at'),
                'text': search_data.get('sanitized_text'),
                'sanitized_text': search_data.get('sanitized_text'),
                'engagement': search_data.get('engagement', 0),
                'likes_count': search_data.get('likes_count', 0),
                'shares_count': search_data.get('shares_count', 0),
                'comments_count': search_data.get('comments_count', 0),
                'views_count': search_data.get('views_count', 0),
                'language_code': search_data.get('language_code'),
                'platform_name': search_data.get('platform_name'),
                'raw_data': tweet_data
            }
            
            # Add link information if available
            inner_link = search_data.get('inner_link')
            if inner_link:
                tweet_record.update({
                    'link_title': inner_link.get('title'),
                    'link_url': inner_link.get('url'),
                    'link_description': inner_link.get('description'),
                    'link_image': inner_link.get('image')
                })
            
            # Insert into database
            result = self.client.table('tweets').insert(tweet_record).execute()
            
            if result.data:
                print(f"✅ Tweet {tweet_record['tweet_id']} inserted successfully")
                return True
            else:
                print(f"❌ Failed to insert tweet {tweet_record['tweet_id']}")
                return False
                
        except Exception as e:
            print(f"❌ Error inserting tweet: {e}")
            return False
    
    def insert_tweets_batch(self, tweets: List[Dict]) -> Dict:
        """Insert multiple tweets in a batch"""
        results = {
            'total': len(tweets),
            'inserted': 0,
            'skipped': 0,
            'errors': 0
        }
        
        for tweet in tweets:
            try:
                if self.insert_tweet(tweet):
                    results['inserted'] += 1
                else:
                    results['skipped'] += 1
            except Exception as e:
                print(f"❌ Error processing tweet: {e}")
                results['errors'] += 1
        
        return results
    
    def get_recent_tweets(self, limit: int = 20) -> List[Dict]:
        """Get recent tweets from the database"""
        try:
            result = self.client.table('tweets')\
                .select('*')\
                .order('published_at', desc=True)\
                .limit(limit)\
                .execute()
            
            return result.data if result.data else []
        except Exception as e:
            print(f"❌ Error fetching tweets: {e}")
            return []
    
    def get_tweet_stats(self) -> Dict:
        """Get statistics about stored tweets"""
        try:
            # Get total count
            count_result = self.client.table('tweets').select('id', count='exact').execute()
            total_tweets = count_result.count if count_result.count else 0
            
            # Get engagement stats
            stats_result = self.client.rpc('get_tweet_stats').execute()
            
            if stats_result.data:
                stats = stats_result.data[0]
                return {
                    'total_tweets': total_tweets,
                    'total_engagement': stats.get('total_engagement', 0),
                    'total_likes': stats.get('total_likes', 0),
                    'total_shares': stats.get('total_shares', 0),
                    'total_comments': stats.get('total_comments', 0),
                    'total_views': stats.get('total_views', 0),
                    'avg_engagement': stats.get('avg_engagement', 0)
                }
            else:
                return {
                    'total_tweets': total_tweets,
                    'total_engagement': 0,
                    'total_likes': 0,
                    'total_shares': 0,
                    'total_comments': 0,
                    'total_views': 0,
                    'avg_engagement': 0
                }
                
        except Exception as e:
            print(f"❌ Error fetching stats: {e}")
            return {
                'total_tweets': 0,
                'total_engagement': 0,
                'total_likes': 0,
                'total_shares': 0,
                'total_comments': 0,
                'total_views': 0,
                'avg_engagement': 0
            }
    
    def check_tweet_exists(self, tweet_id: str) -> bool:
        """Check if a tweet already exists in the database"""
        try:
            result = self.client.table('tweets')\
                .select('id')\
                .eq('tweet_id', tweet_id)\
                .execute()
            
            return len(result.data) > 0
        except Exception as e:
            print(f"❌ Error checking tweet existence: {e}")
            return False
    
    def get_tweets_by_date_range(self, start_date: str, end_date: str) -> List[Dict]:
        """Get tweets within a date range"""
        try:
            result = self.client.table('tweets')\
                .select('*')\
                .gte('published_at', start_date)\
                .lte('published_at', end_date)\
                .order('published_at', desc=True)\
                .execute()
            
            return result.data if result.data else []
        except Exception as e:
            print(f"❌ Error fetching tweets by date range: {e}")
            return []
    
    def mark_tweet_transphobic(self, tweet_id: str, notes: str = "", marked_by: str = "admin") -> bool:
        """Mark a tweet as transphobic"""
        try:
            result = self.client.table('tweets')\
                .update({
                    'is_transphobic': True,
                    'transphobic_notes': notes,
                    'marked_by': marked_by,
                    'marked_at': datetime.now().isoformat()
                })\
                .eq('tweet_id', tweet_id)\
                .execute()
            
            if result.data:
                print(f"✅ Tweet {tweet_id} marked as transphobic")
                return True
            else:
                print(f"❌ Failed to mark tweet {tweet_id} as transphobic")
                return False
                
        except Exception as e:
            print(f"❌ Error marking tweet as transphobic: {e}")
            return False
    
    def unmark_tweet_transphobic(self, tweet_id: str) -> bool:
        """Unmark a tweet as transphobic"""
        try:
            result = self.client.table('tweets')\
                .update({
                    'is_transphobic': False,
                    'transphobic_notes': None,
                    'marked_by': None,
                    'marked_at': None
                })\
                .eq('tweet_id', tweet_id)\
                .execute()
            
            if result.data:
                print(f"✅ Tweet {tweet_id} unmarked as transphobic")
                return True
            else:
                print(f"❌ Failed to unmark tweet {tweet_id}")
                return False
                
        except Exception as e:
            print(f"❌ Error unmarking tweet: {e}")
            return False
    
    def get_transphobic_tweets(self, limit: int = 50) -> List[Dict]:
        """Get all tweets marked as transphobic"""
        try:
            result = self.client.table('tweets')\
                .select('*')\
                .eq('is_transphobic', True)\
                .order('marked_at', desc=True)\
                .limit(limit)\
                .execute()
            
            return result.data if result.data else []
        except Exception as e:
            print(f"❌ Error fetching transphobic tweets: {e}")
            return []
    
    def get_tweet_moderation_status(self, tweet_id: str) -> Dict:
        """Get moderation status of a specific tweet"""
        try:
            result = self.client.table('tweets')\
                .select('is_transphobic, transphobic_notes, marked_by, marked_at')\
                .eq('tweet_id', tweet_id)\
                .execute()
            
            if result.data:
                return result.data[0]
            else:
                return {
                    'is_transphobic': False,
                    'transphobic_notes': None,
                    'marked_by': None,
                    'marked_at': None
                }
                
        except Exception as e:
            print(f"❌ Error fetching tweet moderation status: {e}")
            return {
                'is_transphobic': False,
                'transphobic_notes': None,
                'marked_by': None,
                'marked_at': None
            }

def create_supabase_client() -> SupabaseManager:
    """Create and return a Supabase client instance"""
    return SupabaseManager() 