#!/usr/bin/env python3
"""
Test script for the web interface
"""

import requests
import json
import time

def test_web_interface():
    """Test the web interface endpoints"""
    base_url = "http://localhost:5000"
    
    print("🧪 Testing JK Rowling Tweets Web Interface")
    print("=" * 50)
    
    # Test 1: Main page
    try:
        response = requests.get(f"{base_url}/", timeout=5)
        if response.status_code == 200:
            print("✅ Main page accessible")
        else:
            print(f"❌ Main page error: {response.status_code}")
    except requests.exceptions.RequestException as e:
        print(f"❌ Cannot connect to web server: {e}")
        print("💡 Make sure the web server is running: python3 app.py")
        return False
    
    # Test 2: API endpoint
    try:
        response = requests.get(f"{base_url}/api/tweets?limit=3", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ API endpoint working - {data.get('count', 0)} tweets loaded")
            
            if data.get('tweets'):
                print("📊 Sample tweet data:")
                tweet = data['tweets'][0]
                print(f"   - Date: {tweet.get('date', 'N/A')}")
                print(f"   - Text: {tweet.get('text', 'N/A')[:50]}...")
                print(f"   - Engagement: {tweet.get('engagement', 'N/A')}")
        else:
            print(f"❌ API endpoint error: {response.status_code}")
    except requests.exceptions.RequestException as e:
        print(f"❌ API endpoint error: {e}")
    
    # Test 3: Stats endpoint
    try:
        response = requests.get(f"{base_url}/api/stats", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Stats endpoint working - {data.get('total_tweets', 0)} total tweets")
        else:
            print(f"❌ Stats endpoint error: {response.status_code}")
    except requests.exceptions.RequestException as e:
        print(f"❌ Stats endpoint error: {e}")
    
    print("\n🎉 Web interface test completed!")
    print("🌐 Open http://localhost:5000 in your browser to view the interface")
    return True

if __name__ == "__main__":
    test_web_interface() 