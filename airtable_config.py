# Airtable Configuration for JK Rowling Tweet Recorder

# Airtable Personal Access Token Configuration
AIRTABLE_PERSONAL_ACCESS_TOKEN = "pat8lqnIEXouR0bmM.69e251b05f3ef8ae87ace7b4da4dd1a980372f9d88dcbbec9e4416162e1a896d"
AIRTABLE_BASE_ID = "apptsJizupj6Asx90"
AIRTABLE_TABLE_NAME = "JK Rowling Tweets"

# Airtable will automatically create these fields to match Supabase structure:
# - tweet_id (Single line text)
# - jk_post_id (Single line text) 
# - url (Single line text)
# - published_at (Date)
# - created_at (Date)
# - text (Long text)
# - sanitized_text (Long text)
# - engagement (Number)
# - likes_count (Number)
# - shares_count (Number)
# - comments_count (Number)
# - views_count (Number)
# - language_code (Single line text)
# - platform_name (Single line text)
# - link_title (Single line text)
# - link_url (Single line text)
# - link_description (Long text)
# - link_image (Single line text)
# - is_transphobic (Checkbox) - This is what you'll use to mark tweets!
# - transphobic_notes (Long text)
# - marked_by (Single line text)
# - marked_at (Date)

# Sync Settings
SYNC_INTERVAL = 300  # 5 minutes in seconds
MAX_RECORDS_PER_SYNC = 100 