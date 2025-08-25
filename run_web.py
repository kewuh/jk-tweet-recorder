#!/usr/bin/env python3
"""
Script to run the JK Rowling Tweets Web Interface
"""

import subprocess
import sys
import os
import webbrowser
import time

def check_dependencies():
    """Check if required dependencies are installed"""
    try:
        import flask
        import requests
        print("✅ All dependencies are installed")
        return True
    except ImportError as e:
        print(f"❌ Missing dependency: {e}")
        print("Installing dependencies...")
        try:
            subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], check=True)
            print("✅ Dependencies installed successfully")
            return True
        except subprocess.CalledProcessError:
            print("❌ Failed to install dependencies")
            return False

def check_tweet_data():
    """Check if tweet data exists"""
    tweet_files = [f for f in os.listdir('.') if f.startswith('jk_rowling_tweets_') and f.endswith('.json')]
    if tweet_files:
        latest_file = max(tweet_files, key=os.path.getctime)
        print(f"✅ Found tweet data: {latest_file}")
        return True
    else:
        print("⚠️  No tweet data found")
        print("💡 Run the scraper first: python3 jk_tweet_scraper.py")
        return False

def main():
    print("🚀 Starting JK Rowling Tweets Web Interface")
    print("=" * 50)
    
    # Check dependencies
    if not check_dependencies():
        sys.exit(1)
    
    # Check for tweet data
    has_data = check_tweet_data()
    
    print("\n🌐 Starting web server...")
    print("📱 The web interface will be available at: http://localhost:8080")
    print("🔄 Press Ctrl+C to stop the server")
    print("=" * 50)
    
    # Open browser after a short delay
    def open_browser():
        time.sleep(2)
        try:
            webbrowser.open('http://localhost:8080')
        except:
            pass
    
    # Start browser in background
    import threading
    browser_thread = threading.Thread(target=open_browser)
    browser_thread.daemon = True
    browser_thread.start()
    
    # Start Flask app
    try:
        from app import app
        app.run(debug=False, host='0.0.0.0', port=8080)
    except KeyboardInterrupt:
        print("\n\n👋 Web server stopped")
    except Exception as e:
        print(f"\n❌ Error starting web server: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main() 