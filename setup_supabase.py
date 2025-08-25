#!/usr/bin/env python3
"""
Setup script for Supabase integration
"""

import os
import subprocess
import sys

def check_dependencies():
    """Check if required dependencies are installed"""
    try:
        import supabase
        print("✅ Supabase dependency is installed")
        return True
    except ImportError:
        print("❌ Supabase dependency not found")
        return False

def install_dependencies():
    """Install required dependencies"""
    print("Installing Supabase dependencies...")
    try:
        subprocess.run([sys.executable, "-m", "pip", "install", "supabase", "psycopg2-binary"], check=True)
        print("✅ Dependencies installed successfully")
        return True
    except subprocess.CalledProcessError:
        print("❌ Failed to install dependencies")
        return False

def create_env_file():
    """Create .env file with Supabase configuration"""
    env_file = ".env"
    
    if os.path.exists(env_file):
        print(f"⚠️  {env_file} already exists")
        response = input("Do you want to overwrite it? (y/N): ")
        if response.lower() != 'y':
            print("Skipping .env file creation")
            return
    
    print("\n📝 Creating .env file...")
    print("Please provide your Supabase credentials:")
    
    supabase_url = input("Supabase URL (e.g., https://your-project.supabase.co): ").strip()
    supabase_key = input("Supabase Anon Key: ").strip()
    
    if not supabase_url or not supabase_key:
        print("❌ Both URL and key are required")
        return
    
    env_content = f"""# Supabase Configuration
SUPABASE_URL={supabase_url}
SUPABASE_ANON_KEY={supabase_key}

# Junkipedia API Configuration
JUNKIPEDIA_API_KEY=zT3mTjBMeAZZLSMu13DhH8bY
"""
    
    with open(env_file, 'w') as f:
        f.write(env_content)
    
    print(f"✅ Created {env_file} with your Supabase credentials")

def create_supabase_tables():
    """Provide SQL for creating Supabase tables"""
    print("\n📊 Supabase Table Setup")
    print("=" * 50)
    print("Please run the following SQL in your Supabase SQL Editor:")
    print()
    
    sql_script = """
-- Create tweets table
CREATE TABLE IF NOT EXISTS tweets (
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
    raw_data JSONB
);

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_tweets_published_at ON tweets(published_at);
CREATE INDEX IF NOT EXISTS idx_tweets_engagement ON tweets(engagement);
CREATE INDEX IF NOT EXISTS idx_tweets_tweet_id ON tweets(tweet_id);

-- Create function for getting tweet statistics
CREATE OR REPLACE FUNCTION get_tweet_stats()
RETURNS TABLE (
    total_engagement BIGINT,
    total_likes BIGINT,
    total_shares BIGINT,
    total_comments BIGINT,
    total_views BIGINT,
    avg_engagement NUMERIC
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        COALESCE(SUM(engagement), 0) as total_engagement,
        COALESCE(SUM(likes_count), 0) as total_likes,
        COALESCE(SUM(shares_count), 0) as total_shares,
        COALESCE(SUM(comments_count), 0) as total_comments,
        COALESCE(SUM(views_count), 0) as total_views,
        COALESCE(AVG(engagement), 0) as avg_engagement
    FROM tweets;
END;
$$ LANGUAGE plpgsql;

-- Enable Row Level Security (RLS)
ALTER TABLE tweets ENABLE ROW LEVEL SECURITY;

-- Create policy to allow all operations (you can modify this for security)
CREATE POLICY "Allow all operations on tweets" ON tweets
    FOR ALL USING (true);
"""
    
    print(sql_script)
    print("=" * 50)
    print("After running this SQL, your Supabase database will be ready!")

def test_supabase_connection():
    """Test the Supabase connection"""
    print("\n🔗 Testing Supabase Connection...")
    
    try:
        from supabase_config import create_supabase_client
        supabase = create_supabase_client()
        print("✅ Supabase connection successful!")
        
        # Test basic query
        result = supabase.client.table('tweets').select('id', count='exact').execute()
        print(f"✅ Database query successful! Found {result.count or 0} tweets")
        
        return True
    except Exception as e:
        print(f"❌ Supabase connection failed: {e}")
        return False

def main():
    print("🚀 JK Rowling Tweet Scraper - Supabase Setup")
    print("=" * 50)
    
    # Check dependencies
    if not check_dependencies():
        if not install_dependencies():
            sys.exit(1)
    
    # Create .env file
    create_env_file()
    
    # Show table creation SQL
    create_supabase_tables()
    
    # Test connection
    print("\n" + "=" * 50)
    response = input("Would you like to test the Supabase connection? (y/N): ")
    if response.lower() == 'y':
        test_supabase_connection()
    
    print("\n🎉 Setup complete!")
    print("\nNext steps:")
    print("1. Run the SQL script in your Supabase dashboard")
    print("2. Test the scraper: python3 jk_tweet_scraper_supabase.py")
    print("3. Start the web interface: python3 run_web.py")

if __name__ == "__main__":
    main() 