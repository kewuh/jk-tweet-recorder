# JK Rowling Tweet Recorder & Moderation System

A comprehensive web application for monitoring, recording, and moderating JK Rowling's tweets using the Junkipedia API with Supabase integration for data storage and moderation.

## 🚀 Features

### 📊 **Tweet Monitoring**
- **Real-time tweet scraping** from JK Rowling's Twitter account via Junkipedia API
- **Automatic data storage** in Supabase database
- **Engagement metrics** tracking (likes, shares, comments, views)
- **Link detection** and metadata extraction

### 🛡️ **Moderation System**
- **Admin interface** for marking tweets as transphobic
- **Moderation notes** and tracking system
- **Transphobic tweet management** with unmarking capabilities
- **Audit trail** (who marked, when, notes)

### 🌐 **Web Interfaces**
- **Public interface** displaying recent tweets with moderation status
- **Private admin interface** for moderation tasks
- **Responsive design** with Bootstrap styling
- **Real-time updates** and statistics

## 🛠️ Technology Stack

- **Backend**: Python 3.x, Flask
- **Database**: Supabase (PostgreSQL)
- **API**: Junkipedia API for tweet data
- **Frontend**: HTML, CSS, JavaScript, Bootstrap
- **Authentication**: Custom Flask-based admin auth
- **Deployment**: Local development server

## 📋 Prerequisites

Before running this application, you'll need:

1. **Python 3.7+** installed on your system
2. **Junkipedia API key** and channel ID
3. **Supabase account** with database setup
4. **Environment variables** configured

## 🔧 Installation & Setup

### 1. Clone the Repository
```bash
git clone https://github.com/kewuh/jk-tweet-recorder.git
cd JK_tweet_recorder
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Environment Configuration
Create a `.env` file in the project root with the following variables:

```env
# Junkipedia API Configuration
JUNKIPEDIA_API_KEY=your_api_key_here
JUNKIPEDIA_CHANNEL_ID=your_channel_id_here

# Supabase Configuration
SUPABASE_URL=your_supabase_url_here
SUPABASE_ANON_KEY=your_supabase_anon_key_here
SUPABASE_SERVICE_ROLE_KEY=your_service_role_key_here

# Admin Interface Configuration
ADMIN_USERNAME=admin
ADMIN_PASSWORD=your_secure_password_here
```

### 4. Database Setup
Run the following SQL in your Supabase SQL Editor to create the necessary tables and columns:

```sql
-- Add moderation columns to the tweets table
ALTER TABLE tweets 
ADD COLUMN is_transphobic BOOLEAN DEFAULT FALSE,
ADD COLUMN transphobic_notes TEXT,
ADD COLUMN marked_by VARCHAR(255),
ADD COLUMN marked_at TIMESTAMP WITH TIME ZONE;

-- Create indexes for better performance
CREATE INDEX idx_tweets_is_transphobic ON tweets(is_transphobic);
CREATE INDEX idx_tweets_marked_at ON tweets(marked_at);
```

## 🚀 Running the Application

### Start the Public Web Interface
```bash
python3 run_web.py
```
The public interface will be available at: http://localhost:8080

### Start the Admin Interface
```bash
python3 run_admin.py
```
The admin interface will be available at: http://localhost:8081

**Default admin credentials:**
- Username: `admin`
- Password: `jkrowling2024`

## 📖 Usage Guide

### Public Interface
1. **View recent tweets** with engagement metrics
2. **See moderation status** for each tweet
3. **Access tweet links** and metadata
4. **Monitor statistics** and data freshness

### Admin Interface
1. **Login** with admin credentials
2. **View recent tweets** for moderation
3. **Mark tweets as transphobic** with notes
4. **Manage transphobic tweets** (view, unmark)
5. **Track moderation history**

### Tweet Moderation Process
1. **Review tweets** in the admin dashboard
2. **Click "Mark as Transphobic"** for problematic content
3. **Add notes** explaining the decision
4. **View transphobic tweets** in dedicated section
5. **Unmark tweets** if needed with audit trail

## 🔒 Security Features

- **Environment variable protection** for sensitive data
- **Admin authentication** with session management
- **Row Level Security (RLS)** in Supabase
- **Input validation** and sanitization
- **CSRF protection** in forms

## 📊 Data Structure

### Tweet Schema
```sql
CREATE TABLE tweets (
    id SERIAL PRIMARY KEY,
    tweet_id VARCHAR(255) UNIQUE,
    published_at TIMESTAMP WITH TIME ZONE,
    sanitized_text TEXT,
    url VARCHAR(500),
    engagement INTEGER,
    likes_count INTEGER,
    shares_count INTEGER,
    comments_count INTEGER,
    views_count INTEGER,
    link_title VARCHAR(500),
    link_url VARCHAR(500),
    link_description TEXT,
    link_image VARCHAR(500),
    is_transphobic BOOLEAN DEFAULT FALSE,
    transphobic_notes TEXT,
    marked_by VARCHAR(255),
    marked_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
```

## 🔧 Configuration Files

- **`config.py`**: Junkipedia API configuration
- **`supabase_config.py`**: Supabase client and database operations
- **`admin_config.py`**: Admin interface credentials
- **`requirements.txt`**: Python dependencies

## 🐛 Troubleshooting

### Common Issues

1. **Port already in use**
   ```bash
   lsof -ti:8080 | xargs kill -9
   lsof -ti:8081 | xargs kill -9
   ```

2. **Supabase connection errors**
   - Verify environment variables are set correctly
   - Check Supabase project status
   - Ensure database schema is properly configured

3. **API rate limiting**
   - Check Junkipedia API quotas
   - Implement request throttling if needed

4. **Template not found errors**
   - Ensure all template files are in the `templates/` directory
   - Check file permissions

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is for educational and research purposes. Please ensure compliance with Twitter's Terms of Service and applicable laws when using this tool.

## ⚠️ Disclaimer

This tool is designed for monitoring and analysis purposes. Users are responsible for:
- Complying with Twitter's Terms of Service
- Respecting privacy and data protection laws
- Using the moderation features responsibly
- Ensuring ethical use of the collected data

## 📞 Support

For issues, questions, or contributions:
1. Check the troubleshooting section
2. Review the code documentation
3. Create an issue in the repository
4. Contact the maintainers

---

**Last Updated**: August 2025
**Version**: 1.0.0 