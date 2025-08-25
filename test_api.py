#!/usr/bin/env python3
"""
Test script for Junkipedia API connection
"""

import requests
from config import API_KEY, BASE_URL, JK_CHANNEL_ID

def test_api_connection():
    """Test basic API connection"""
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    
    # Test basic endpoint
    try:
        response = requests.get(f"{BASE_URL}/posts", headers=headers, params={"limit": 1})
        print(f"API Response Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print("✅ API connection successful!")
            print(f"Response keys: {list(data.keys())}")
            return True
        else:
            print(f"❌ API connection failed with status {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Error connecting to API: {e}")
        return False

def test_jk_channel():
    """Test fetching JK Rowling's channel specifically"""
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    
    try:
        response = requests.get(
            f"{BASE_URL}/posts", 
            headers=headers, 
            params={
                "channel_ids": [JK_CHANNEL_ID],
                "limit": 5
            }
        )
        
        print(f"\nJK Channel Test Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print("✅ JK Rowling channel access successful!")
            print(f"Posts found: {len(data.get('data', []))}")
            return True
        else:
            print(f"❌ JK channel test failed with status {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Error testing JK channel: {e}")
        return False

if __name__ == "__main__":
    print("Testing Junkipedia API connection...")
    print(f"API Key: {API_KEY[:10]}...")
    print(f"Base URL: {BASE_URL}")
    print(f"JK Channel ID: {JK_CHANNEL_ID}")
    print("-" * 50)
    
    # Test basic connection
    basic_test = test_api_connection()
    
    # Test JK channel
    jk_test = test_jk_channel()
    
    print("-" * 50)
    if basic_test and jk_test:
        print("🎉 All tests passed! You can now run the main scraper.")
    else:
        print("⚠️  Some tests failed. Please check your API key and configuration.") 