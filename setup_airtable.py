#!/usr/bin/env python3
"""
Setup script for Airtable integration
"""

from airtable_sync import create_airtable_sync

def main():
    print("🚀 Airtable Integration Setup")
    print("=" * 50)
    print()
    print("This will help you set up Airtable for manual tweet moderation.")
    print("You'll be able to log into Airtable and manually mark tweets as transphobic.")
    print()
    
    # Check if Airtable is configured
    airtable = create_airtable_sync()
    
    if not airtable.enabled:
        print("⚠️  Airtable not configured. Please update airtable_config.py with your credentials.")
        airtable.create_airtable_table()
        print()
        print("🔧 Configuration Steps:")
        print("1. Follow the table setup instructions above")
        print("2. Get your Personal Access Token from https://airtable.com/account -> Developer hub")
        print("3. Get your Base ID from your Airtable URL")
        print("4. Update airtable_config.py with your credentials")
        print()
        print("❌ Airtable not configured yet.")
        print("Please update airtable_config.py with your credentials.")
        print()
        print("📋 Next Steps:")
        print("1. Set up your Airtable table")
        print("2. Configure your Personal Access Token")
        print("3. Run: python3 sync_to_airtable.py")
        print("4. Mark tweets as transphobic in Airtable")
        print("5. View results on the public interface")
    else:
        print("✅ Airtable is configured!")
        print("You can now run: python3 sync_to_airtable.py")
        print("Then log into Airtable to mark tweets as transphobic.")

if __name__ == "__main__":
    main() 