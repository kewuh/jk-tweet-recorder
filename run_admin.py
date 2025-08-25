#!/usr/bin/env python3
"""
Admin Interface Runner for JK Rowling Tweet Recorder
"""

import os
import sys
import subprocess
import webbrowser
from pathlib import Path

def check_dependencies():
    """Check if required dependencies are installed"""
    required_packages = ['flask', 'supabase']
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print(f"❌ Missing dependencies: {', '.join(missing_packages)}")
        print("Installing missing packages...")
        try:
            subprocess.check_call([sys.executable, '-m', 'pip', 'install'] + missing_packages)
            print("✅ Dependencies installed successfully")
        except subprocess.CalledProcessError:
            print("❌ Failed to install dependencies")
            return False
    
    return True

def check_env_file():
    """Check if .env file exists"""
    if not os.path.exists('.env'):
        print("❌ .env file not found")
        print("Please run setup_supabase.py first to configure your Supabase credentials")
        return False
    return True

def main():
    print("🚀 Starting JK Rowling Tweet Admin Interface")
    print("=" * 50)
    
    # Check dependencies
    if not check_dependencies():
        print("❌ Failed to check dependencies")
        return
    
    # Check .env file
    if not check_env_file():
        print("❌ Environment not configured")
        return
    
    print("✅ All dependencies are installed")
    print("✅ Environment configured")
    print("🌐 Starting admin server...")
    print("🔐 Admin interface will be available at: http://localhost:8081")
    print("📝 Login credentials:")
    print("   Username: admin")
    print("   Password: jkrowling2024")
    print("🔄 Press Ctrl+C to stop the server")
    print("=" * 50)
    
    # Start the admin server
    try:
        subprocess.run([sys.executable, 'admin_app.py'])
    except KeyboardInterrupt:
        print("\n🛑 Admin server stopped")
    except Exception as e:
        print(f"❌ Error starting admin server: {e}")

if __name__ == '__main__':
    main() 