#!/usr/bin/env python3
"""
Pokémon TCG Restock Monitor - High Intensity Mode

Runs during known restock windows for more frequent checking.
Use during: Tue-Fri 7-10 AM (Walmart), Mon/Wed/Fri 8-11 AM (Target), Weekdays 10 AM-3 PM ET (Pokemon Center)

Usage:
    python3 restock_monitor.py --high-intensity  # Run every 30 seconds
    python3 restock_monitor.py --check           # Single check
    python3 restock_monitoring.py --test         # Test Discord
"""

import os
import sys
import json
import time
import argparse
import requests
from datetime import datetime, timezone

# Config (env-only - no hardcoded secrets)
DISCORD_WEBHOOK = os.environ.get("DISCORD_WEBHOOK_URL", "")

# Restock windows (Pacific Time)
RESTOCK_WINDOWS = {
    "walmart": {"days": ["tue", "wed", "thu", "fr"], "start": 7, "end": 10},
    "target": {"days": ["mon", "wed", "fri"], "start": 8, "end": 11},
    "pokemoncenter": {"days": ["mon", "tue", "wed", "thu", "fri"], "start": 10, "end": 15}  # ET
}

# Search queries for each retailer
SEARCH_QUERIES = {
    "walmart": [
        "Pokemon TCG restock Walmart in stock",
        "Pokemon ETB Walmart available",
        "walmart pokemon trading card game restock"
    ],
    "target": [
        "Pokemon TCG restock Target available",
        "Pokemon Elite Trainer Box Target",
        "target pokemon tcg restock"
    ],
    "pokemoncenter": [
        "Pokemon Center restock",
        "Pokemon TCG Pokemon Center in stock",
        "pokemoncenter.com restock"
    ]
}


def is_in_restock_window():
    """Check if current time is in any restock window."""
    now = datetime.now()
    hour = now.hour
    day = now.strftime("%a").lower()[:3]
    
    for store, config in RESTOCK_WINDOWS.items():
        if day in config["days"]:
            # Pokemon Center is in ET, add ~3 hours for comparison
            store_hour = hour
            if store == "pokemoncenter":
                store_hour = (hour + 3) % 24
            
            if config["start"] <= store_hour < config["end"]:
                return True, store
    return False, None


def run_check():
    """Run restock check using OpenClaw's web_search tool."""
    import subprocess
    import json
    
    results = []
    seen = set()
    
    for retailer, queries in SEARCH_QUERIES.items():
        for query in queries:
            try:
                result = subprocess.run([
                    sys.executable, "-c", f'''
import json, sys
sys.path.insert(0, "/home/profeeder/.npm-global/lib/node_modules/openclaw")
from tools.web import web_search_sync
r = web_search_sync({{"query": "{query}", "count": 5}})
print(json.dumps(r))
'''
                ], capture_output=True, text=True, timeout=30)
                
                if result.returncode == 0:
                    data = json.loads(result.stdout)
                    for item in data.get("results", []):
                        url = item.get("url", "")
                        if url and url not in seen:
                            seen.add(url)
                            
                            # Check if in stock
                            content = f"{item.get('title', '')} {item.get('description', '')}".lower()
                            if any(kw in content for kw in ["in stock", "available", "add to cart", "restock"]):
                                results.append({
                                    "title": item.get("title", "")[:80],
                                    "url": url,
                                    "retailer": retailer,
                                    "description": item.get("description", "")[:100]
                                })
            except Exception as e:
                print(f"Error: {e}")
    
    return results


def send_alert(results: list):
    """Send restock alert to Discord."""
    if not results:
        return 0
    
    embed = {
        "embeds": [{
            "title": "🎴 Restock Alert!",
            "color": 5763714,
            "fields": [
                {"name": "Items Found", "value": str(len(results)), "inline": True},
                {"name": "Time", "value": datetime.now().strftime("%I:%M %p"), "inline": True},
                {"name": "Type", "value": "Stock Found", "inline": True}
            ],
            "footer": {"text": "pokemon-restock-monitor"},
            "timestamp": datetime.now(timezone.utc).isoformat()
        }]
    }
    
    # Add up to 5 items
    for item in results[:5]:
        emoji = {"walmart": "🛒", "target": "🎯", "pokemoncenter": "🎮"}.get(item.get("retailer"), "🎴")
        embed["embeds"][0]["fields"].append({
            "name": f"{emoji} {item.get('retailer', 'Store')}",
            "value": f"[{item.get('title', 'Item')}]({item.get('url', '')})",
            "inline": False
        })
    
    try:
        resp = requests.post(DISCORD_WEBHOOK, json=embed, timeout=15)
        return len(results) if resp.status_code in [200, 204] else 0
    except Exception as e:
        print(f"Discord error: {e}")
        return 0


def test_discord():
    """Test Discord webhook."""
    resp = requests.post(DISCORD_WEBHOOK, json={"embeds": [{"title": "🧪 Test", "color": 5763714}]}, timeout=10)
    print(f"Discord: {'OK' if resp.status_code in [200, 204] else 'FAILED'}")
    return resp.status_code in [200, 204]


def high_intensity_mode():
    """Run in high intensity mode (every 30 seconds) during restock windows."""
    print("🎴 High Intensity Restock Monitor")
    print("=" * 50)
    print("Running every 30 seconds during restock windows...")
    print("Press Ctrl+C to stop\n")
    
    check_count = 0
    alert_count = 0
    
    while True:
        try:
            in_window, store = is_in_restock_window()
            
            if in_window:
                print(f"🔍 [{check_count}] Checking restocks ({store} active window)...")
                results = run_check()
                if results:
                    sent = send_alert(results)
                    if sent:
                        alert_count += sent
                        print(f"   🚨 Sent {sent} restock alert(s)!")
                    else:
                        print(f"   Found {len(results)} but no alert")
                else:
                    print(f"   ✅ No new restocks")
            else:
                in_window_str, _ = is_in_restock_window()
                if not in_window_str and check_count % 20 == 0:
                    print(f"💤 [{check_count}] Outside restock windows (check anyway)")
            
            check_count += 1
            time.sleep(30)  # 30 seconds during windows
            
        except KeyboardInterrupt:
            print(f"\n🛑 Stopped. Ran {check_count} checks, sent {alert_count} alerts.")
            break


def main():
    parser = argparse.ArgumentParser(description="Pokemon TCG Restock Monitor")
    parser.add_argument("--check", action="store_true", help="Single check")
    parser.add_argument("--high-intensity", action="store_true", help="High intensity mode (30s checks)")
    parser.add_argument("--test", action="store_true", help="Test Discord")
    args = parser.parse_args()
    
    print("🎴 Pokemon TCG Restock Monitor")
    print("=" * 50)
    
    if args.test:
        test_discord()
        return
    
    if args.high_intensity:
        high_intensity_mode()
        return
    
    if args.check:
        in_window, store = is_in_restock_window()
        print(f"Restock window: {store if in_window else 'None'}")
        print()
        results = run_check()
        print(f"Found: {len(results)} restock mentions")
        send_alert(results)
        return
    
    print("Usage:")
    print("  python3 restock_monitor.py --high-intensity  # During restock windows")
    print("  python3 restock_monitor.py --check           # Single check")
    print("  python3 restock_monitor.py --test            # Test Discord")


if __name__ == "__main__":
    main()