#!/usr/bin/env python3
"""
Admin interface for JK Rowling Tweet Recorder
Private interface for moderating tweets and marking them as transphobic
"""

from flask import Flask, render_template, request, redirect, url_for, session, jsonify, flash
import admin_auth
import admin_config
from supabase_config import create_supabase_client
import os
from datetime import datetime

app = Flask(__name__)
app.secret_key = admin_config.SECRET_KEY

# Initialize Supabase client
try:
    supabase = create_supabase_client()
except Exception as e:
    print(f"❌ Failed to initialize Supabase: {e}")
    supabase = None

@app.route('/')
def root():
    """Redirect root to admin login"""
    return redirect(url_for('admin_login'))

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    """Admin login page"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        if admin_auth.login(username, password):
            flash('Login successful!', 'success')
            return redirect(url_for('admin_dashboard'))
        else:
            flash('Invalid username or password', 'error')
    
    return render_template('admin_login.html')

@app.route('/admin/logout')
def admin_logout():
    """Admin logout"""
    admin_auth.logout()
    flash('Logged out successfully', 'success')
    return redirect(url_for('admin_login'))

@app.route('/admin')
@admin_auth.login_required
def admin_dashboard():
    """Admin dashboard"""
    return render_template('admin_dashboard.html', admin_auth=admin_auth)

@app.route('/admin/tweets')
@admin_auth.login_required
def admin_tweets():
    """Admin tweets page for moderation"""
    try:
        # Get recent tweets for moderation
        tweets = supabase.get_recent_tweets(limit=50) if supabase else []
        
        # Add moderation status to each tweet
        for tweet in tweets:
            if supabase:
                moderation_status = supabase.get_tweet_moderation_status(tweet.get('tweet_id', ''))
                tweet['is_transphobic'] = moderation_status.get('is_transphobic', False)
                tweet['transphobic_notes'] = moderation_status.get('transphobic_notes', '')
                tweet['marked_by'] = moderation_status.get('marked_by', '')
                tweet['marked_at'] = moderation_status.get('marked_at', '')
            else:
                tweet['is_transphobic'] = False
                tweet['transphobic_notes'] = ''
                tweet['marked_by'] = ''
                tweet['marked_at'] = ''
        
        return render_template('admin_tweets.html', tweets=tweets, admin_auth=admin_auth)
    except Exception as e:
        flash(f'Error loading tweets: {e}', 'error')
        return render_template('admin_tweets.html', tweets=[], admin_auth=admin_auth)

@app.route('/admin/api/mark-transphobic', methods=['POST'])
@admin_auth.login_required
def mark_transphobic():
    """API endpoint to mark a tweet as transphobic"""
    try:
        data = request.get_json()
        tweet_id = data.get('tweet_id')
        notes = data.get('notes', '')
        
        if not tweet_id:
            return jsonify({'success': False, 'error': 'Tweet ID is required'})
        
        if supabase:
            success = supabase.mark_tweet_transphobic(
                tweet_id=tweet_id,
                notes=notes,
                marked_by=admin_auth.get_current_user()
            )
            
            if success:
                return jsonify({'success': True, 'message': 'Tweet marked as transphobic'})
            else:
                return jsonify({'success': False, 'error': 'Failed to mark tweet'})
        else:
            return jsonify({'success': False, 'error': 'Supabase not available'})
            
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/admin/api/unmark-transphobic', methods=['POST'])
@admin_auth.login_required
def unmark_transphobic():
    """API endpoint to unmark a tweet as transphobic"""
    try:
        data = request.get_json()
        tweet_id = data.get('tweet_id')
        
        if not tweet_id:
            return jsonify({'success': False, 'error': 'Tweet ID is required'})
        
        if supabase:
            success = supabase.unmark_tweet_transphobic(tweet_id=tweet_id)
            
            if success:
                return jsonify({'success': True, 'message': 'Tweet unmarked'})
            else:
                return jsonify({'success': False, 'error': 'Failed to unmark tweet'})
        else:
            return jsonify({'success': False, 'error': 'Supabase not available'})
            
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/admin/transphobic-tweets')
@admin_auth.login_required
def transphobic_tweets():
    """Page showing all tweets marked as transphobic"""
    try:
        if supabase:
            tweets = supabase.get_transphobic_tweets(limit=100)
        else:
            tweets = []
        
        return render_template('transphobic_tweets.html', tweets=tweets, admin_auth=admin_auth)
    except Exception as e:
        flash(f'Error loading transphobic tweets: {e}', 'error')
        return render_template('transphobic_tweets.html', tweets=[], admin_auth=admin_auth)

@app.route('/admin/api/tweets')
@admin_auth.login_required
def admin_api_tweets():
    """API endpoint for admin to get tweets"""
    try:
        limit = request.args.get('limit', 50, type=int)
        tweets = supabase.get_recent_tweets(limit=limit) if supabase else []
        
        # Add moderation status
        for tweet in tweets:
            if supabase:
                moderation_status = supabase.get_tweet_moderation_status(tweet.get('tweet_id', ''))
                tweet['is_transphobic'] = moderation_status.get('is_transphobic', False)
                tweet['transphobic_notes'] = moderation_status.get('transphobic_notes', '')
                tweet['marked_by'] = moderation_status.get('marked_by', '')
                tweet['marked_at'] = moderation_status.get('marked_at', '')
            else:
                tweet['is_transphobic'] = False
                tweet['transphobic_notes'] = ''
                tweet['marked_by'] = ''
                tweet['marked_at'] = ''
        
        return jsonify({
            'tweets': tweets,
            'count': len(tweets),
            'total_available': len(tweets)
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=8081) 