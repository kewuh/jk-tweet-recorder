#!/usr/bin/env python3
"""
Airtable sync module for JK Rowling Tweet Recorder
Handles syncing tweets to Airtable and checking for transphobic flags
"""

import requests
import json
import os
from datetime import datetime
from typing import Dict, List, Optional
import airtable_config

class AirtableSync:
    def __init__(self):
        self.personal_access_token = airtable_config.AIRTABLE_PERSONAL_ACCESS_TOKEN
        self.base_id = airtable_config.AIRTABLE_BASE_ID
        self.table_name = airtable_config.AIRTABLE_TABLE_NAME
        
        if self.personal_access_token == "your_personal_access_token_here" or self.base_id == "your_base_id_here":
            print("⚠️  Airtable not configured. Please update airtable_config.py with your credentials.")
            self.enabled = False
        else:
            self.enabled = True
        
        self.base_url = f"https://api.airtable.com/v0/{self.base_id}/{self.table_name}"
        self.headers = {
            'Authorization': f'Bearer {self.personal_access_token}',
            'Content-Type': 'application/json'
        }
    
    def _format_tweet_for_airtable(self, tweet_data: Dict) -> Dict:
        """Format tweet data for Airtable insertion"""
        # Extract data from the nested structure
        attributes = tweet_data.get('attributes', {})
        search_data = attributes.get('search_data_fields', {})
        
        # Format dates for Airtable (convert ISO string to YYYY-MM-DD format)
        published_at = attributes.get('published_at', '')
        created_at = attributes.get('created_at', '')
        
        # Convert ISO date strings to YYYY-MM-DD format for Airtable
        if published_at:
            try:
                from datetime import datetime
                dt = datetime.fromisoformat(published_at.replace('Z', '+00:00'))
                published_at = dt.strftime('%Y-%m-%d')
            except:
                published_at = ''
        
        if created_at:
            try:
                from datetime import datetime
                dt = datetime.fromisoformat(created_at.replace('Z', '+00:00'))
                created_at = dt.strftime('%Y-%m-%d')
            except:
                created_at = ''
        
        # Only include fields that have been created in Airtable
        formatted_data = {
            'tweet_id': search_data.get('post_uid', ''),
            'jk_post_id': str(attributes.get('id', '')),
            'url': attributes.get('url', ''),
            'published_at': published_at,
            'created_at': created_at,
            'text': search_data.get('full_text', ''),
            'sanitized_text': search_data.get('full_text', ''),  # Same as text for now
            'is_transphobic': False,  # Default value
            'transphobic_notes': '',  # Default value
            'marked_by': ''  # Default value
        }
        
        # Only include marked_at if it has a value (Airtable doesn't like empty dates)
        # We'll add this field later when tweets are actually marked as transphobic
        
        return formatted_data
    
    def sync_tweet_to_airtable(self, tweet_data: Dict) -> bool:
        """Sync a single tweet to Airtable using Supabase field names"""
        if not self.enabled:
            return False
        
        try:
            # Format the tweet data for Airtable
            formatted_data = self._format_tweet_for_airtable(tweet_data)
            
            # Check if tweet already exists
            tweet_id = formatted_data.get('tweet_id')
            if tweet_id and self.get_tweet_by_id(tweet_id):
                print(f"⏭️  Tweet {tweet_id} already exists in Airtable")
                return True
            
            # Prepare the data for Airtable API
            airtable_record = {
                'fields': formatted_data
            }
            
            # Send to Airtable
            response = requests.post(
                self.base_url,
                headers=self.headers,
                json=airtable_record
            )
            
            if response.status_code == 200:
                print(f"✅ Synced tweet {tweet_id} to Airtable")
                return True
            else:
                print(f"❌ Failed to sync tweet {tweet_id}: {response.text}")
                return False
                
        except Exception as e:
            print(f"❌ Error syncing tweet: {e}")
            return False
    
    def get_tweet_by_id(self, tweet_id: str) -> Optional[Dict]:
        """Get a tweet record from Airtable by tweet ID"""
        if not self.enabled:
            return None
        
        try:
            # Filter by tweet ID (using same field name as Supabase)
            params = {
                'filterByFormula': f"{{tweet_id}}='{tweet_id}'"
            }
            
            response = requests.get(
                self.base_url,
                headers=self.headers,
                params=params
            )
            
            if response.status_code == 200:
                data = response.json()
                if data.get('records'):
                    return data['records'][0]
            
            return None
            
        except Exception as e:
            print(f"❌ Error getting tweet from Airtable: {e}")
            return None
    
    def get_transphobic_tweets(self) -> List[Dict]:
        """Get all tweets marked as transphobic from Airtable"""
        if not self.enabled:
            return []
        
        try:
            # Filter by transphobic flag (using same field name as Supabase)
            params = {
                'filterByFormula': '{is_transphobic}=1',
                'maxRecords': airtable_config.MAX_RECORDS_PER_SYNC
            }
            
            response = requests.get(
                self.base_url,
                headers=self.headers,
                params=params
            )
            
            if response.status_code == 200:
                data = response.json()
                return data.get('records', [])
            else:
                print(f"❌ Error getting transphobic tweets: {response.text}")
                return []
                
        except Exception as e:
            print(f"❌ Error getting transphobic tweets: {e}")
            return []
    
    def get_tweet_moderation_status(self, tweet_id: str) -> Dict:
        """Get moderation status of a specific tweet from Airtable"""
        if not self.enabled:
            return {
                'is_transphobic': False,
                'transphobic_notes': '',
                'marked_by': '',
                'marked_at': ''
            }
        
        try:
            record = self.get_tweet_by_id(tweet_id)
            if record:
                fields = record.get('fields', {})
                return {
                    'is_transphobic': fields.get('is_transphobic', False),
                    'transphobic_notes': fields.get('transphobic_notes', ''),
                    'marked_by': fields.get('marked_by', ''),
                    'marked_at': fields.get('marked_at', '')
                }
            else:
                return {
                    'is_transphobic': False,
                    'transphobic_notes': '',
                    'marked_by': '',
                    'marked_at': ''
                }
                
        except Exception as e:
            print(f"❌ Error getting tweet moderation status: {e}")
            return {
                'is_transphobic': False,
                'transphobic_notes': '',
                'marked_by': '',
                'marked_at': ''
            }
    
    def sync_all_tweets(self, tweets: List[Dict]) -> Dict:
        """Sync all tweets to Airtable"""
        if not self.enabled:
            return {'total': len(tweets), 'synced': 0, 'skipped': 0, 'errors': 0}
        
        results = {
            'total': len(tweets),
            'synced': 0,
            'skipped': 0,
            'errors': 0
        }
        
        for tweet in tweets:
            try:
                if self.sync_tweet_to_airtable(tweet):
                    results['synced'] += 1
                else:
                    results['skipped'] += 1
            except Exception as e:
                print(f"❌ Error processing tweet: {e}")
                results['errors'] += 1
        
        return results
    
    def create_airtable_table(self):
        """Print instructions for creating the Airtable table"""
        print("📋 Airtable Table Setup Instructions:")
        print("=" * 50)
        print("1. Go to https://airtable.com and create a new base")
        print("2. Create a table named 'JK Rowling Tweets'")
        print("3. Add the following fields (exactly as shown):")
        print()
        
        # List all fields that match Supabase structure
        fields = [
            ('tweet_id', 'Single line text'),
            ('jk_post_id', 'Single line text'),
            ('url', 'Single line text'),
            ('published_at', 'Date'),
            ('created_at', 'Date'),
            ('text', 'Long text'),
            ('sanitized_text', 'Long text'),
            ('engagement', 'Number'),
            ('likes_count', 'Number'),
            ('shares_count', 'Number'),
            ('comments_count', 'Number'),
            ('views_count', 'Number'),
            ('language_code', 'Single line text'),
            ('platform_name', 'Single line text'),
            ('link_title', 'Single line text'),
            ('link_url', 'Single line text'),
            ('link_description', 'Long text'),
            ('link_image', 'Single line text'),
            ('is_transphobic', 'Checkbox'),
            ('transphobic_notes', 'Long text'),
            ('marked_by', 'Single line text'),
            ('marked_at', 'Date')
        ]
        
        for field_name, field_type in fields:
            if field_name == 'is_transphobic':
                print(f"   - {field_name} ({field_type}) ← Use this to mark tweets!")
            else:
                print(f"   - {field_name} ({field_type})")
        
        print()
        print("4. Get your Personal Access Token from https://airtable.com/account -> Developer hub")
        print("5. Get your Base ID from the URL: https://airtable.com/BASE_ID/...")
        print("6. Update airtable_config.py with your credentials")
        print("=" * 50)

def create_airtable_sync() -> AirtableSync:
    """Create and return an Airtable sync instance"""
    return AirtableSync() 