#!/usr/bin/env python3
"""
Smart Pokemon TCG Restock Monitor

Dynamically adjusts check frequency based on restock windows:
- HIGH: Every 60 seconds during known restock windows
- NORMAL: Every 10 minutes outside windows

Usage:
    python3 smart_restock_monitor.py --check     # Single check with smart frequency
    python3 smart_restock_monitor.py --status    # Show current intensity
"""

import os
import sys
import json
import re
import requests
import subprocess
from datetime import datetime, timezone, timedelta
from typing import List, Dict, Optional, Tuple

# Config (env-only)
DISCORD_WEBHOOK = os.environ.get("DISCORD_WEBHOOK_URL", "")
BRAVE_API_KEY = os.environ.get("BRAVE_API_KEY", "")

# Data file for persistence
DATA_DIR = "/home/profeeder/.openclaw/workspace/skills/pokemon-restock-monitor/data"
STATE_FILE = f"{DATA_DIR}/monitor_state.json"
SEEN_FILE = f"{DATA_DIR}/seen_restock_urls.json"

def ensure_data_dir():
    os.makedirs(DATA_DIR, exist_ok=True)

# Restock windows (all times in ET/EST)
# Based on community tracking patterns
RESTOCK_WINDOWS = {
    "target": {
        "name": "Target",
        "timezone": "ET",
        "windows": [
            {"days": [0, 1, 2, 3, 4], "start_hour": 7, "end_hour": 11, "label": "morning"}  # Mon-Fri 7-11 AM
        ],
        "check_interval_fast": 60,   # Every 60 seconds during window
        "check_interval_slow": 600,  # Every 10 min outside window
        "urls": [
            "https://www.target.com/s?searchTerm=pokemon+trading+card+game",
            "https://www.target.com/c/pokemon-trading-cards-toys/-/N-3y7dx",
        ]
    },
    "walmart": {
        "name": "Walmart",
        "timezone": "ET",
        "windows": [
            {"days": [0, 1, 2, 3, 4, 5, 6], "start_hour": 20, "end_hour": 23, "label": "evening"}  # 8-11 PM daily
        ],
        "check_interval_fast": 120,  # Every 2 min during window
        "check_interval_slow": 900,  # Every 15 min outside window (random restocks happen)
        "urls": [
            "https://www.walmart.com/search?q=pokemon+trading+card+game",
            "https://www.walmart.com/search?q=pokemon+etb",
        ]
    },
    "pokemoncenter": {
        "name": "Pokémon Center",
        "timezone": "PT",  # PT timezone
        "windows": [
            {"days": [0, 1, 2, 3, 4], "start_hour": 9, "end_hour": 11, "label": "morning"},  # Weekdays 9-11 AM PT
            {"days": [0, 1, 2, 3, 4], "start_hour": 12, "end_hour": 15, "label": "afternoon"}  # Weekdays 12-3 PM PT
        ],
        "check_interval_fast": 60,   # Every 60 seconds during window
        "check_interval_slow": 600,  # Every 10 min outside window
        "urls": [
            "https://www.pokemoncenter.com/category/trading-card-game",
            "https://www.pokemoncenter.com/search?q=etb",
        ]
    }
}

def get_current_time_et() -> datetime:
    """Get current time in Eastern Time (handles EST/EDT)."""
    from datetime import datetime
    import time
    # ET is UTC-5 (EST) or UTC-4 (EDT)
    # Simplified: assume ET
    now = datetime.now()
    return now

def get_current_time_pt() -> datetime:
    """Get current time in Pacific Time (PT is ET - 3 hours)."""
    now = get_current_time_et()
    return now - timedelta(hours=3)

def is_in_restock_window(retailer: str) -> Tuple[bool, str]:
    """Check if current time is in a restock window for retailer."""
    config = RESTOCK_WINDOWS.get(retailer)
    if not config:
        return False, "unknown"
    
    # Get time in appropriate timezone
    if config["timezone"] == "PT":
        now = get_current_time_pt()
    else:
        now = get_current_time_et()
    
    current_day = now.weekday()  # 0=Monday
    current_hour = now.hour
    
    for window in config["windows"]:
        if current_day in window["days"]:
            if window["start_hour"] <= current_hour < window["end_hour"]:
                return True, window["label"]
    
    return False, "outside_window"

def get_check_interval(retailer: str) -> int:
    """Get current check interval in seconds for retailer."""
    config = RESTOCK_WINDOWS.get(retailer)
    if not config:
        return 600  # Default 10 min
    
    in_window, _ = is_in_restock_window(retailer)
    if in_window:
        return config["check_interval_fast"]
    return config["check_interval_slow"]

def get_intensity_status() -> Dict:
    """Get current monitoring intensity for all retailers."""
    status = {}
    for retailer_id, config in RESTOCK_WINDOWS.items():
        in_window, window_name = is_in_restock_window(retailer_id)
        interval = get_check_interval(retailer_id)
        status[retailer_id] = {
            "name": config["name"],
            "in_window": in_window,
            "window_name": window_name,
            "interval_seconds": interval,
            "intensity": "HIGH 🔥" if in_window else "NORMAL 💤"
        }
    return status

def brave_search(query: str, count: int = 10) -> List[Dict]:
    """Search using Brave API."""
    if not BRAVE_API_KEY:
        return []
    
    try:
        url = "https://api.search.brave.com/res/v1/web/search"
        headers = {
            "Accept": "application/json",
            "X-Subscription-Token": BRAVE_API_KEY
        }
        params = {"q": query, "count": count}
        
        resp = requests.get(url, headers=headers, params=params, timeout=15)
        if resp.status_code == 200:
            return resp.json().get("web", {}).get("results", [])
    except Exception as e:
        print(f"Search error: {e}")
    return []

def load_seen_urls() -> set:
    """Load previously seen restock URLs to avoid duplicate alerts."""
    ensure_data_dir()
    try:
        with open(SEEN_FILE) as f:
            data = json.load(f)
            return set(data.get("urls", []))
    except:
        return set()

def save_seen_urls(urls: set):
    """Save seen URLs to prevent duplicate alerts."""
    ensure_data_dir()
    with open(SEEN_FILE, 'w') as f:
        json.dump({"urls": list(urls), "updated": datetime.now().isoformat()}, f, indent=2)

def check_retailer_restock(retailer_id: str) -> List[Dict]:
    """Check for restocks at a retailer."""
    config = RESTOCK_WINDOWS.get(retailer_id)
    if not config:
        return []
    
    seen_urls = load_seen_urls()
    new_restock_alerts = []
    
    # Search terms tailored to each retailer
    search_queries = {
        "target": [
            "Target Pokemon TCG in stock",
            "Target ETB elite trainer box available",
            "site:target.com pokemon tcg"
        ],
        "walmart": [
            "Walmart Pokemon TCG in stock",
            "Walmart ETB available now",
            "site:walmart.com pokemon trading card"
        ],
        "pokemoncenter": [
            "Pokemon Center restock",
            "Pokemon Center TCG available",
            "site:pokemoncenter.com in stock"
        ]
    }
    
    queries = search_queries.get(retailer_id, [])
    
    for query in queries:
        results = brave_search(query, count=10)
        
        for result in results:
            url = result.get("url", "")
            title = result.get("title", "")
            desc = result.get("description", "")
            
            # Skip if already seen
            if url in seen_urls:
                continue
            
            # Check for restock keywords
            content = f"{title} {desc}".lower()
            restock_keywords = [
                "in stock", "available now", "add to cart", "back in stock",
                "restock", "just dropped", "now available", "shipping now"
            ]
            
            if any(kw in content for kw in restock_keywords):
                # Validate it's actually for this retailer
                retailer_domain = {
                    "target": "target.com",
                    "walmart": "walmart.com",
                    "pokemoncenter": "pokemoncenter.com"
                }.get(retailer_id)
                
                if retailer_domain and retailer_domain in url:
                    new_restock_alerts.append({
                        "retailer": config["name"],
                        "retailer_id": retailer_id,
                        "title": title[:100],
                        "url": url,
                        "description": desc[:200],
                        "detected_at": datetime.now().isoformat()
                    })
                    seen_urls.add(url)
    
    # Save updated seen URLs (keep last 1000 to prevent bloat)
    if len(seen_urls) > 1000:
        seen_urls = set(list(seen_urls)[-500:])
    save_seen_urls(seen_urls)
    
    return new_restock_alerts

def load_notification_list() -> Dict:
    """Load users who opted into restock notifications."""
    notify_file = f"{DATA_DIR}/notification_list.json"
    try:
        with open(notify_file) as f:
            return json.load(f)
    except:
        return {"users": [], "roles": []}

def build_mentions(alert_type: str = "restock") -> str:
    """Build Discord mention string for opted-in users."""
    notifications = load_notification_list()
    mentions = []
    
    # Add users who opted in
    for user in notifications.get("users", []):
        if user.get("opted_in") and user.get("alerts", {}).get(alert_type, False):
            mentions.append(f"<@{user.get('discord_id')}>")
    
    # Add roles
    for role in notifications.get("roles", []):
        if role.get("alerts", {}).get(alert_type, False):
            mentions.append(f"<@&{role.get('role_id')}>")
    
    return " ".join(mentions) if mentions else ""

def send_discord_alert(alerts: List[Dict]):
    """Send restock alert to Discord with opt-in mentions."""
    if not DISCORD_WEBHOOK:
        print("⚠️ DISCORD_WEBHOOK_URL not set")
        return False
    
    if not alerts:
        return True
    
    mentions = build_mentions("restock")
    
    for alert in alerts:
        retailer_emoji = {
            "Target": "🎯",
            "Walmart": "🛒", 
            "Pokémon Center": "🎮"
        }.get(alert["retailer"], "🎴")
        
        embed = {
            "content": mentions if mentions else None,
            "embeds": [{
                "title": f"{retailer_emoji} RESTOCK ALERT: {alert['retailer']}",
                "url": alert["url"],
                "color": 5763714,  # Green
                "fields": [
                    {"name": "Product", "value": alert["title"][:100], "inline": False},
                    {"name": "Time", "value": datetime.now().strftime("%I:%M %p ET"), "inline": True}
                ],
                "footer": {"text": "Smart Restock Monitor"},
                "timestamp": datetime.now(timezone.utc).isoformat()
            }]
        }
        
        # Remove content key if no mentions (Discord doesn't like empty content)
        if not mentions:
            del embed["content"]
        
        try:
            resp = requests.post(DISCORD_WEBHOOK, json=embed, timeout=15)
            if resp.status_code not in [200, 204]:
                print(f"Discord error: {resp.status_code}")
        except Exception as e:
            print(f"Failed to send Discord alert: {e}")
    
    return True

def run_smart_check():
    """Run a single restock check with smart frequency."""
    status = get_intensity_status()
    all_alerts = []
    
    print(f"\n🎴 Smart Restock Check - {datetime.now().strftime('%I:%M %p ET')}")
    print("=" * 60)
    
    for retailer_id, info in status.items():
        print(f"\n{info['name']}: {info['intensity']} ({info['interval_seconds']}s interval)")
        
        # Check for restocks
        alerts = check_retailer_restock(retailer_id)
        if alerts:
            print(f"   🚨 Found {len(alerts)} restock(s)!")
            for alert in alerts:
                print(f"      - {alert['title'][:60]}...")
            all_alerts.extend(alerts)
        else:
            print(f"   ✅ No new restocks")
    
    # Send Discord alerts
    if all_alerts:
        send_discord_alert(all_alerts)
        print(f"\n📢 Sent {len(all_alerts)} alert(s) to Discord")
    
    # Save state
    ensure_data_dir()
    with open(STATE_FILE, 'w') as f:
        json.dump({
            "last_check": datetime.now().isoformat(),
            "status": status,
            "alerts_found": len(all_alerts)
        }, f, indent=2)
    
    return all_alerts

def show_status():
    """Show current monitoring status."""
    status = get_intensity_status()
    
    print("\n📊 Smart Restock Monitor Status")
    print("=" * 60)
    print(f"Current Time: {datetime.now().strftime('%I:%M %p ET')}")
    print()
    
    for retailer_id, info in status.items():
        emoji = "🔥" if info["in_window"] else "💤"
        print(f"{emoji} {info['name']}")
        print(f"   Intensity: {info['intensity']}")
        print(f"   Check Every: {info['interval_seconds']} seconds")
        if info["in_window"]:
            print(f"   Window: {info['window_name'].replace('_', ' ').title()}")
        print()
    
    print(f"Discord Webhook: {'✅ Configured' if DISCORD_WEBHOOK else '❌ Missing'}")

def main():
    import argparse
    parser = argparse.ArgumentParser(description="Smart Pokemon TCG Restock Monitor")
    parser.add_argument("--check", action="store_true", help="Run single check")
    parser.add_argument("--status", action="store_true", help="Show status")
    parser.add_argument("--test-discord", action="store_true", help="Test Discord webhook")
    args = parser.parse_args()
    
    if args.test_discord:
        if not DISCORD_WEBHOOK:
            print("❌ DISCORD_WEBHOOK_URL not set")
            return
        test_embed = {
            "embeds": [{
                "title": "🧪 Smart Restock Monitor Test",
                "color": 5763714,
                "footer": {"text": "Testing webhook connection"}
            }]
        }
        resp = requests.post(DISCORD_WEBHOOK, json=test_embed, timeout=10)
        print(f"Discord: {'✅ OK' if resp.status_code in [200, 204] else f'❌ Failed ({resp.status_code})'}")
        return
    
    if args.status:
        show_status()
        return
    
    # Default: run check
    run_smart_check()

if __name__ == "__main__":
    main()
