from functools import wraps
from flask import session, redirect, url_for, flash, request
import admin_config
from datetime import datetime, timedelta

def login_required(f):
    """Decorator to require login for admin routes"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not is_logged_in():
            return redirect(url_for('admin_login'))
        return f(*args, **kwargs)
    return decorated_function

def is_logged_in():
    """Check if user is logged in and session is valid"""
    if 'admin_logged_in' not in session:
        return False
    
    # Check session timeout
    if 'login_time' in session:
        login_time = datetime.fromisoformat(session['login_time'])
        if datetime.now() - login_time > timedelta(seconds=admin_config.SESSION_TIMEOUT):
            logout()
            return False
    
    return session['admin_logged_in']

def login(username, password):
    """Authenticate admin user"""
    if username == admin_config.ADMIN_USERNAME and password == admin_config.ADMIN_PASSWORD:
        session['admin_logged_in'] = True
        session['login_time'] = datetime.now().isoformat()
        session['username'] = username
        return True
    return False

def logout():
    """Logout admin user"""
    session.pop('admin_logged_in', None)
    session.pop('login_time', None)
    session.pop('username', None)

def get_current_user():
    """Get current logged in user"""
    if is_logged_in():
        return session.get('username')
    return None 