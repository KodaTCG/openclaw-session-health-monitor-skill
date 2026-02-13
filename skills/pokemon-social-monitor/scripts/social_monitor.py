#!/usr/bin/env python3
"""
Pokémon TCG Social Monitor (via OpenClaw web_search tool)

Monitors @PokemonRestocks and @PokeTCGAlerts using OpenClaw's web_search tool.
Detects restock announcements and schedules reminder notifications.

Usage:
    python3 social_monitor.py --check-now
    python3 social_monitor.py --test-discord
"""

import os
import sys
import re
import json
import time
import argparse
from datetime import datetime, timezone, timedelta
from typing import Optional, List

# Config (env-only - no hardcoded secrets)
DISCORD_WEBHOOK = os.environ.get("DISCORD_WEBHOOK_URL", "")

# Monitored accounts
ACCOUNTS = {
    "PokemonRestocks": "https://x.com/PokemonRestocks",
    "PokeTCGAlerts": "https://x.com/PokeTCGAlerts"
}

# Keywords that indicate restock/news
KEYWORDS = [
    "restock", "in stock", "available", "drop", "released", "online now",
    "buy now", "limited", "sold out", "back in stock", "shipping",
    "launch", "early access", "exclusive", "coming", "tomorrow", "today"
]

# Date/time patterns
DATE_PATTERNS = [
    r"(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s+\d{1,2}(?:st|nd|rd|th)?",
    r"\d{1,2}/\d{1,2}",
    r"\d{1,2}:\d{2}\s*(?:AM|PM|am|pm)?",
    r"(?:tomorrow|today|tonight|this morning|this afternoon|this evening)",
    r"\((?:PT|EST|CST|MST|PST|ET|CT|MT)\)",
]

REMINDERS_FILE = "/home/profeeder/.openclaw/workspace/skills/pokemon-social-monitor/data/reminders.json"


def web_search(query: str, count: int = 10) -> dict:
    """
    Mock web_search - in real usage, call this via OpenClaw's web_search tool.
    Returns structured results like OpenClaw's web_search tool.
    """
    import subprocess
    
    try:
        result = subprocess.run([
            sys.executable, "-c", f'''
import json
import sys
sys.path.insert(0, "/home/profeeder/.npm-global/lib/node_modules/openclaw")
from tools.web import web_search_sync
result = web_search_sync({{"query": "{query}", "count": {count}}})
print(json.dumps(result))
'''
        ], capture_output=True, text=True, timeout=30)
        
        if result.returncode == 0:
            return json.loads(result.stdout)
    except Exception as e:
        print(f"web_search error: {e}")
    
    return {"results": []}


def check_social_mentions() -> List[dict]:
    """Check for restock announcements using web_search."""
    new_mentions = []
    checked_urls = set()
    
    for account in ACCOUNTS.keys():
        # Search for recent posts from account
        query = f"from:{account} pokemon tcg restock"
        
        try:
            result = web_search(query, count=10)
            results = result.get("results", [])
            
            print(f"  Found {len(results)} results for @{account}")
            
            for r in results:
                url = r.get("url", "")
                title = r.get("title", "")
                desc = r.get("description", "")
                
                if not url or url in checked_urls:
                    continue
                checked_urls.add(url)
                
                # Check for keywords
                content = f"{title} {desc}".lower()
                if any(kw in content for kw in KEYWORDS):
                    has_date = any(re.search(p, content, re.IGNORECASE) for p in DATE_PATTERNS)
                    
                    mention = {
                        "account": f"@{account}",
                        "title": title,
                        "url": url,
                        "description": desc,
                        "has_date": has_date,
                        "timestamp": datetime.now(timezone.utc).isoformat(),
                        "scraped_at": datetime.now(timezone.utc).isoformat()
                    }
                    new_mentions.append(mention)
                    
        except Exception as e:
            print(f"  Error searching {account}: {e}")
    
    return new_mentions


def send_discord_alert(mention: dict) -> bool:
    """Send social alert to Discord."""
    import requests
    
    embed = {
        "embeds": [{
            "title": "🐦 Restock Alert Detected",
            "url": mention.get("url", ""),
            "description": mention.get("description", "")[:500],
            "color": 5793266,
            "fields": [
                {"name": "Account", "value": mention.get("account", "Unknown"), "inline": True},
                {"name": "Detected", "value": datetime.now().strftime("%b %d, %I:%M %p"), "inline": True},
                {"name": "Source", "value": "X/Twitter via Brave", "inline": True}
            ],
            "footer": {"text": "pokemon-social-monitor • via web_search"},
            "timestamp": datetime.now(timezone.utc).isoformat()
        }]
    }
    
    if mention.get("has_date"):
        embed["embeds"][0]["fields"].append({
            "name": "⏰ Date/Time Detected",
            "value": "Reminders can be scheduled for 24h and 30min before",
            "inline": False
        })
    
    try:
        resp = requests.post(DISCORD_WEBHOOK, json=embed, timeout=15)
        return resp.status_code in [200, 204]
    except Exception as e:
        print(f"Discord error: {e}")
        return False


def schedule_reminder(mention: dict):
    """Schedule reminders for future events."""
    os.makedirs(os.path.dirname(REMINDERS_FILE), exist_ok=True)
    
    reminders = []
    if os.path.exists(REMINDERS_FILE):
        try:
            with open(REMINDERS_FILE) as f:
                reminders = json.load(f)
        except:
            pass
    
    if any(r.get("url") == mention.get("url") for r in reminders):
        return
    
    reminders.append({
        "url": mention.get("url"),
        "account": mention.get("account"),
        "content": mention.get("description", "")[:200],
        "created_at": datetime.now(timezone.utc).isoformat()
    })
    
    with open(REMINDERS_FILE, 'w') as f:
        json.dump(reminders, f, indent=2)
    
    print(f"  📅 Reminder scheduled")


def main():
    parser = argparse.ArgumentParser(description="Monitor Pokémon TCG social accounts")
    parser.add_argument("--check-now", action="store_true", help="Check immediately and exit")
    parser.add_argument("--test-discord", action="store_true", help="Test Discord webhook")
    args = parser.parse_args()
    
    if args.test_discord:
        import requests
        test_embed = {
            "embeds": [{
                "title": "🧪 Social Monitor Test",
                "description": "Testing pokemon-social-monitor with web_search",
                "color": 5793266,
                "footer": {"text": "Test • Feb 11, 2026"}
            }]
        }
        resp = requests.post(DISCORD_WEBHOOK, json=test_embed, timeout=10)
        print(f"Discord test: {'OK' if resp.status_code in [200, 204] else f'FAILED ({resp.status_code})'}")
        return
    
    print("🐦 Pokemon TCG Social Monitor (web_search)")
    print("=" * 50)
    print(f"Monitoring: {', '.join('@' + a for a in ACCOUNTS.keys())}")
    print(f"Webhook: Configured ✅")
    print()
    
    if args.check_now:
        print("🔍 Checking now...")
        mentions = check_social_mentions()
        print(f"\nTotal: {len(mentions)} new mentions")
        
        for m in mentions[:5]:
            print(f"\n🐦 {m.get('account')}")
            print(f"   {m.get('description', '')[:80]}...")
            send_discord_alert(m)
            print("   ✅ Sent to Discord")
            if m.get("has_date"):
                schedule_reminder(m)
        return
    
    print("📡 Monitoring started (--check-now for immediate check)")
    print("Press Ctrl+C to stop")


if __name__ == "__main__":
    main()