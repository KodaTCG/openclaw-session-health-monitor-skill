#!/usr/bin/env python3
"""
Pokemon TCG Twitter/X Monitor

Monitors @PokemonRestocks and @PokeTCGAlerts for restock announcements.
Tries multiple methods: Nitter (free), RSS, or Brave Search fallback.

Usage:
    python3 twitter_monitor.py --check      # Check for new tweets
    python3 twitter_monitor.py --daemon     # Run continuously
"""

import os
import sys
import json
import re
import requests
import feedparser
from datetime import datetime, timezone, timedelta
from typing import List, Dict, Optional

# Config (env-only)
DISCORD_WEBHOOK = os.environ.get("DISCORD_WEBHOOK_URL", "")
BRAVE_API_KEY = os.environ.get("BRAVE_API_KEY", "")

# Data storage
DATA_DIR = "/home/profeeder/.openclaw/workspace/skills/pokemon-social-monitor/data"
SEEN_TWEETS_FILE = f"{DATA_DIR}/seen_tweets.json"

# Accounts to monitor
MONITORED_ACCOUNTS = {
    "PokemonRestocks": {
        "handle": "@PokemonRestocks",
        "url": "https://x.com/PokemonRestocks",
        "nitter_feed": "https://nitter.privacydev.net/PokemonRestocks/rss",
        "priority": "high"
    },
    "PokeTCGAlerts": {
        "handle": "@PokeTCGAlerts", 
        "url": "https://x.com/PokeTCGAlerts",
        "nitter_feed": "https://nitter.privacydev.net/PokeTCGAlerts/rss",
        "priority": "high"
    }
}

# Keywords that indicate restock/important news
PRIORITY_KEYWORDS = [
    "restock", "in stock", "available", "drop", "released", "online now",
    "buy now", "limited", "sold out", "back in stock", "shipping",
    "launch", "early access", "exclusive"
]

SECONDARY_KEYWORDS = [
    "tomorrow", "today", "tonight", "this morning", "this afternoon",
    "coming soon", "announced"
]

RETAILER_KEYWORDS = [
    "target", "walmart", "pokemon center", "gamestop", "best buy",
    "costco", "sam's club", "amazon"
]

def ensure_data_dir():
    os.makedirs(DATA_DIR, exist_ok=True)

def load_seen_tweets() -> set:
    """Load IDs of tweets we've already processed."""
    ensure_data_dir()
    try:
        with open(SEEN_TWEETS_FILE) as f:
            data = json.load(f)
            return set(data.get("tweet_ids", []))
    except:
        return set()

def save_seen_tweets(tweet_ids: set):
    """Save tweet IDs to prevent duplicate alerts."""
    ensure_data_dir()
    # Keep only last 1000 to prevent file bloat
    ids = list(tweet_ids)[-1000:]
    with open(SEEN_TWEETS_FILE, 'w') as f:
        json.dump({
            "tweet_ids": ids,
            "updated": datetime.now().isoformat()
        }, f, indent=2)

def fetch_nitter_rss(feed_url: str) -> List[Dict]:
    """Fetch tweets via Nitter RSS feed."""
    try:
        resp = requests.get(feed_url, timeout=15, headers={
            "User-Agent": "Mozilla/5.0 (compatible; OpenClaw/1.0)"
        })
        if resp.status_code == 200:
            feed = feedparser.parse(resp.content)
            tweets = []
            for entry in feed.entries:
                tweet = {
                    "id": entry.get("id", entry.get("link", "")),
                    "url": entry.get("link", ""),
                    "title": entry.get("title", ""),
                    "content": entry.get("summary", ""),
                    "published": entry.get("published", ""),
                    "author": entry.get("author", "")
                }
                tweets.append(tweet)
            return tweets
    except Exception as e:
        print(f"Nitter RSS error: {e}")
    return []

def search_via_brave(account: str) -> List[Dict]:
    """Fallback: Search for recent tweets via Brave."""
    if not BRAVE_API_KEY:
        return []
    
    try:
        url = "https://api.search.brave.com/res/v1/web/search"
        headers = {
            "Accept": "application/json",
            "X-Subscription-Token": BRAVE_API_KEY
        }
        # Search for recent posts from account
        query = f"from:{account} pokemon tcg restock OR in stock"
        params = {"q": query, "count": 10}
        
        resp = requests.get(url, headers=headers, params=params, timeout=15)
        if resp.status_code == 200:
            results = resp.json().get("web", {}).get("results", [])
            tweets = []
            for r in results:
                if "x.com" in r.get("url", "") or "twitter.com" in r.get("url", ""):
                    tweets.append({
                        "id": r.get("url", ""),
                        "url": r.get("url", ""),
                        "title": r.get("title", ""),
                        "content": r.get("description", ""),
                        "published": "recent",
                        "author": account,
                        "source": "brave_search"
                    })
            return tweets
    except Exception as e:
        print(f"Brave search error: {e}")
    return []

def score_tweet_importance(tweet: Dict) -> tuple:
    """
    Score tweet importance based on content.
    Returns (priority_score, alert_type)
    """
    content = f"{tweet.get('title', '')} {tweet.get('content', '')}".lower()
    
    score = 0
    
    # Check for priority keywords
    for kw in PRIORITY_KEYWORDS:
        if kw in content:
            score += 10
    
    # Check for secondary keywords
    for kw in SECONDARY_KEYWORDS:
        if kw in content:
            score += 5
    
    # Check for retailer mentions
    for kw in RETAILER_KEYWORDS:
        if kw in content:
            score += 3
    
    # Determine alert type
    if score >= 15:
        return score, "🔥 URGENT"
    elif score >= 10:
        return score, "⚡ HIGH"
    elif score >= 5:
        return score, "📢 MEDIUM"
    else:
        return score, "💬 LOW"

def check_all_accounts() -> List[Dict]:
    """Check all monitored accounts for new tweets."""
    seen_tweets = load_seen_tweets()
    new_alerts = []
    
    print(f"\n🐦 Twitter Monitor Check - {datetime.now().strftime('%I:%M %p')}")
    print("=" * 60)
    
    for account_name, config in MONITORED_ACCOUNTS.items():
        print(f"\n📡 Checking @{account_name}...")
        
        # Try Nitter first
        tweets = fetch_nitter_rss(config["nitter_feed"])
        source = "nitter"
        
        # Fallback to Brave if Nitter fails
        if not tweets:
            handle = config["handle"].replace("@", "")
            tweets = search_via_brave(handle)
            source = "brave_search"
        
        if not tweets:
            print(f"   ⚠️ No data from {source}")
            continue
        
        print(f"   ✅ Got {len(tweets)} tweet(s) from {source}")
        
        for tweet in tweets:
            tweet_id = tweet.get("id", "")
            
            # Skip if already seen
            if tweet_id in seen_tweets:
                continue
            
            seen_tweets.add(tweet_id)
            
            # Score importance
            score, priority = score_tweet_importance(tweet)
            
            # Only alert on medium+ priority
            if score >= 5:
                alert = {
                    "account": config["handle"],
                    "account_name": account_name,
                    "url": tweet.get("url", ""),
                    "title": tweet.get("title", "")[:100],
                    "content": tweet.get("content", "")[:300],
                    "priority": priority,
                    "score": score,
                    "source": source,
                    "detected_at": datetime.now().isoformat()
                }
                new_alerts.append(alert)
                print(f"   🚨 {priority} alert (score: {score})")
                print(f"      {alert['title'][:60]}...")
    
    # Save seen tweets
    save_seen_tweets(seen_tweets)
    
    return new_alerts

def load_notification_list() -> Dict:
    """Load who wants to be notified."""
    notify_file = "/home/profeeder/.openclaw/workspace/skills/pokemon-discord-notifier/data/notification_list.json"
    try:
        with open(notify_file) as f:
            return json.load(f)
    except:
        return {"users": [], "roles": []}

def build_mentions() -> str:
    """Build mention string for opted-in users."""
    notifications = load_notification_list()
    mentions = []
    
    for user in notifications.get("users", []):
        if user.get("opted_in") and user.get("alerts", {}).get("social", False):
            mentions.append(f"<@{user['discord_id']}>")
    
    for role in notifications.get("roles", []):
        if role.get("alerts", {}).get("social", False):
            mentions.append(f"<@&{role['role_id']}>")
    
    return " ".join(mentions)

def send_discord_alerts(alerts: List[Dict]):
    """Send social alerts to Discord."""
    if not DISCORD_WEBHOOK:
        print("⚠️ DISCORD_WEBHOOK_URL not set")
        return
    
    mentions = build_mentions()
    
    for alert in alerts:
        embed = {
            "content": mentions if mentions else None,
            "embeds": [{
                "title": f"🐦 {alert['priority']} | {alert['account']}",
                "url": alert["url"],
                "description": alert["content"][:500],
                "color": 5793266,  # Blue
                "fields": [
                    {"name": "Source", "value": alert["source"].upper(), "inline": True},
                    {"name": "Score", "value": str(alert["score"]), "inline": True},
                    {"name": "Detected", "value": datetime.now().strftime("%I:%M %p"), "inline": True}
                ],
                "footer": {"text": "Twitter Monitor"},
                "timestamp": datetime.now(timezone.utc).isoformat()
            }]
        }
        
        if not mentions:
            del embed["content"]
        
        try:
            resp = requests.post(DISCORD_WEBHOOK, json=embed, timeout=15)
            if resp.status_code not in [200, 204]:
                print(f"Discord error: {resp.status_code}")
        except Exception as e:
            print(f"Failed to send alert: {e}")

def run_check():
    """Run a single check."""
    alerts = check_all_accounts()
    
    if alerts:
        print(f"\n📢 Sending {len(alerts)} alert(s) to Discord")
        send_discord_alerts(alerts)
    else:
        print("\n✅ No important updates found")
    
    return alerts

def main():
    import argparse
    parser = argparse.ArgumentParser(description="Pokemon TCG Twitter Monitor")
    parser.add_argument("--check", action="store_true", help="Check once and exit")
    parser.add_argument("--daemon", action="store_true", help="Run continuously")
    parser.add_argument("--test-discord", action="store_true", help="Test Discord")
    args = parser.parse_args()
    
    if args.test_discord:
        if not DISCORD_WEBHOOK:
            print("❌ DISCORD_WEBHOOK_URL not set")
            return
        test_embed = {
            "embeds": [{
                "title": "🧪 Twitter Monitor Test",
                "description": "Testing connection to Discord",
                "color": 5793266
            }]
        }
        resp = requests.post(DISCORD_WEBHOOK, json=test_embed, timeout=10)
        print(f"Discord: {'✅ OK' if resp.status_code in [200, 204] else f'❌ Failed ({resp.status_code})'}")
        return
    
    if args.daemon:
        print("🐦 Twitter Monitor Daemon")
        print("Checking every 5 minutes...")
        while True:
            try:
                run_check()
                print(f"  → Sleeping 5 minutes...")
                import time
                time.sleep(300)  # 5 minutes
            except KeyboardInterrupt:
                print("\n🛑 Stopped")
                break
    else:
        # Default: single check
        run_check()

if __name__ == "__main__":
    main()
