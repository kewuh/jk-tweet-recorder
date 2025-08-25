// JK Rowling Tweets Web Interface JavaScript

let autoRefreshInterval = null;
let autoRefreshActive = false;

// Initialize the application
document.addEventListener('DOMContentLoaded', function() {
    loadTweets();
    loadStats();
    
    // Set up event listeners
    document.getElementById('tweet-limit').addEventListener('change', loadTweets);
    
    // Update time every minute
    setInterval(updateTime, 60000);
});

// Load tweets from the API
async function loadTweets() {
    const container = document.getElementById('tweets-container');
    const limit = document.getElementById('tweet-limit').value;
    
    // Show loading state
    container.innerHTML = `
        <div class="text-center">
            <div class="spinner-border text-primary" role="status">
                <span class="visually-hidden">Loading...</span>
            </div>
            <p class="mt-2">Loading tweets...</p>
        </div>
    `;
    
    try {
        const response = await fetch(`/api/tweets?limit=${limit}`);
        const data = await response.json();
        
        if (data.tweets && data.tweets.length > 0) {
            displayTweets(data.tweets);
            updateLastUpdated(data.last_updated);
        } else {
            container.innerHTML = `
                <div class="text-center">
                    <i class="fas fa-exclamation-triangle text-warning" style="font-size: 3rem;"></i>
                    <h4 class="mt-3">No tweets found</h4>
                    <p class="text-muted">No tweets are currently available. Try running the scraper first.</p>
                </div>
            `;
        }
    } catch (error) {
        console.error('Error loading tweets:', error);
        container.innerHTML = `
            <div class="error-message">
                <i class="fas fa-exclamation-circle me-2"></i>
                Error loading tweets. Please try again.
            </div>
        `;
    }
}

// Display tweets in the container
function displayTweets(tweets) {
    const container = document.getElementById('tweets-container');
    
    if (tweets.length === 0) {
        container.innerHTML = '<p class="text-center text-muted">No tweets available.</p>';
        return;
    }
    
    const tweetsHTML = tweets.map(tweet => createTweetHTML(tweet)).join('');
    container.innerHTML = tweetsHTML;
}

// Create HTML for a single tweet
function createTweetHTML(tweet) {
    const engagementHTML = `
        <div class="tweet-engagement">
            <div class="engagement-item likes">
                <i class="fas fa-heart"></i>
                <span>${formatNumber(tweet.likes)}</span>
            </div>
            <div class="engagement-item shares">
                <i class="fas fa-retweet"></i>
                <span>${formatNumber(tweet.shares)}</span>
            </div>
            <div class="engagement-item comments">
                <i class="fas fa-comment"></i>
                <span>${formatNumber(tweet.comments)}</span>
            </div>
            <div class="engagement-item views">
                <i class="fas fa-eye"></i>
                <span>${formatNumber(tweet.views)}</span>
            </div>
            <div class="engagement-item">
                <i class="fas fa-chart-line"></i>
                <span>${formatNumber(tweet.engagement)} total</span>
            </div>
            <div class="engagement-item supabase-status">
                <i class="fas fa-database"></i>
                <span class="status-badge ${tweet.supabase_status === 'Stored' ? 'stored' : 'not-stored'}">${tweet.supabase_status}</span>
            </div>
            ${tweet.is_transphobic ? `
                <div class="engagement-item transphobic-status">
                    <i class="fas fa-exclamation-triangle text-danger"></i>
                    <span class="status-badge transphobic">Transphobic</span>
                </div>
            ` : ''}
        </div>
    `;
    
    let linkHTML = '';
    if (tweet.link) {
        linkHTML = `
            <div class="link-card">
                <div class="link-title">${tweet.link.title || 'Link'}</div>
                ${tweet.link.description ? `<div class="link-description">${tweet.link.description}</div>` : ''}
                <a href="${tweet.link.url}" target="_blank" class="link-url">
                    <i class="fas fa-external-link-alt me-1"></i>
                    ${tweet.link.url}
                </a>
                ${tweet.link.image ? `<img src="${tweet.link.image}" alt="Link preview" class="link-image">` : ''}
            </div>
        `;
    }
    
    return `
        <div class="card tweet-card" data-tweet-id="${tweet.id}">
            <div class="card-body">
                <div class="tweet-header">
                    <div class="tweet-avatar">
                        <i class="fas fa-feather-alt"></i>
                    </div>
                    <div class="tweet-meta">
                        <div class="tweet-author">J.K. Rowling</div>
                        <div class="tweet-date">
                            <i class="fas fa-clock me-1"></i>
                            ${tweet.date}
                        </div>
                    </div>
                </div>
                
                <div class="tweet-content">
                    ${formatTweetText(tweet.text)}
                </div>
                
                ${linkHTML}
                
                ${engagementHTML}
                
                <div class="mt-3">
                    <a href="${tweet.url}" target="_blank" class="btn btn-outline-primary btn-sm">
                        <i class="fab fa-twitter me-1"></i>
                        View on Twitter
                    </a>
                </div>
            </div>
        </div>
    `;
}

// Format tweet text with proper line breaks and links
function formatTweetText(text) {
    if (!text) return '';
    
    // Replace URLs with clickable links
    const urlRegex = /(https?:\/\/[^\s]+)/g;
    text = text.replace(urlRegex, '<a href="$1" target="_blank" class="text-primary">$1</a>');
    
    // Replace @mentions with styled spans
    const mentionRegex = /@(\w+)/g;
    text = text.replace(mentionRegex, '<span class="text-primary fw-bold">@$1</span>');
    
    // Replace hashtags with styled spans
    const hashtagRegex = /#(\w+)/g;
    text = text.replace(hashtagRegex, '<span class="text-info fw-bold">#$1</span>');
    
    // Convert line breaks to <br> tags
    text = text.replace(/\n/g, '<br>');
    
    return text;
}

// Load statistics
async function loadStats() {
    try {
        const response = await fetch('/api/stats');
        const stats = await response.json();
        
        if (stats.error) {
            console.error('Error loading stats:', stats.error);
            return;
        }
        
        // Update statistics cards
        document.getElementById('total-tweets').textContent = stats.total_tweets;
        document.getElementById('total-engagement').textContent = stats.total_engagement;
        document.getElementById('total-likes').textContent = stats.total_likes;
        document.getElementById('total-shares').textContent = stats.total_shares;
        document.getElementById('total-comments').textContent = stats.total_comments;
        document.getElementById('total-views').textContent = stats.total_views;
        
    } catch (error) {
        console.error('Error loading stats:', error);
    }
}

// Toggle auto-refresh functionality
function toggleAutoRefresh() {
    const button = document.querySelector('button[onclick="toggleAutoRefresh()"]');
    const text = document.getElementById('auto-refresh-text');
    const icon = button.querySelector('i');
    
    if (autoRefreshActive) {
        // Stop auto-refresh
        clearInterval(autoRefreshInterval);
        autoRefreshActive = false;
        button.classList.remove('auto-refresh-active');
        icon.className = 'fas fa-play me-2';
        text.textContent = 'Auto Refresh';
    } else {
        // Start auto-refresh
        autoRefreshInterval = setInterval(() => {
            loadTweets();
            loadStats();
        }, 30000); // Refresh every 30 seconds
        autoRefreshActive = true;
        button.classList.add('auto-refresh-active');
        icon.className = 'fas fa-pause me-2';
        text.textContent = 'Stop Auto Refresh';
    }
}

// Update last updated time
function updateLastUpdated(time) {
    const elements = ['last-updated', 'footer-updated'];
    elements.forEach(id => {
        const element = document.getElementById(id);
        if (element) {
            element.textContent = time || 'Unknown';
        }
    });
}

// Update current time
function updateTime() {
    const now = new Date();
    const timeString = now.toLocaleString();
    
    // Update any time displays that show current time
    const timeElements = document.querySelectorAll('.current-time');
    timeElements.forEach(element => {
        element.textContent = timeString;
    });
}

// Format numbers with K, M suffixes
function formatNumber(num) {
    if (num === null || num === undefined) return '0';
    
    if (num >= 1000000) {
        return (num / 1000000).toFixed(1) + 'M';
    } else if (num >= 1000) {
        return (num / 1000).toFixed(1) + 'K';
    } else {
        return num.toString();
    }
}

// Show notification
function showNotification(message, type = 'info') {
    const notification = document.createElement('div');
    notification.className = `alert alert-${type} alert-dismissible fade show position-fixed`;
    notification.style.cssText = 'top: 20px; right: 20px; z-index: 9999; min-width: 300px;';
    notification.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    document.body.appendChild(notification);
    
    // Auto-remove after 5 seconds
    setTimeout(() => {
        if (notification.parentNode) {
            notification.remove();
        }
    }, 5000);
}

// Handle keyboard shortcuts
document.addEventListener('keydown', function(event) {
    // Ctrl/Cmd + R to refresh
    if ((event.ctrlKey || event.metaKey) && event.key === 'r') {
        event.preventDefault();
        loadTweets();
        loadStats();
        showNotification('Tweets refreshed!', 'success');
    }
    
    // Ctrl/Cmd + A to toggle auto-refresh
    if ((event.ctrlKey || event.metaKey) && event.key === 'a') {
        event.preventDefault();
        toggleAutoRefresh();
    }
});

// Add smooth scrolling for better UX
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function (e) {
        e.preventDefault();
        const target = document.querySelector(this.getAttribute('href'));
        if (target) {
            target.scrollIntoView({
                behavior: 'smooth',
                block: 'start'
            });
        }
    });
}); 