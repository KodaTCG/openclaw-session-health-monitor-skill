#!/usr/bin/env python3
"""
Pokemon TCG Monitor - Auto Intensity Controller

Automatically switches between HIGH and NORMAL intensity based on restock windows:
- HIGH: Every 30 seconds during restock windows
- NORMAL: Every 5 minutes outside restock windows

This script should be run continuously (e.g., via cron every minute). It handles
the intensity switching automatically.

Usage:
    python3 auto_monitor.py              # Run in foreground
    python3 auto_monitor.py --daemon     # Run as background daemon
"""

import os
import sys
import time
import signal
import argparse
import subprocess
import requests
from datetime import datetime, timezone
from threading import Thread, Event

# Config (env-only - no hardcoded secrets)
DISCORD_WEBHOOK = os.environ.get("DISCORD_WEBHOOK_URL", "")
TELEMETRY_FILE = "/home/profeeder/.openclaw/workspace/skills/pokemon-restock-monitor/data/intensity_state.json"

# Restock windows (PT)
RESTOCK_WINDOWS = {
    "walmart": {"days": ["tue", "wed", "thu", "fr"], "start": 7, "end": 10, "intensity": "high"},
    "target": {"days": ["mon", "wed", "fri"], "start": 8, "end": 11, "intensity": "high"},
    "pokemoncenter": {"days": ["mon", "tue", "wed", "thu", "fri"], "start": 10, "end": 15, "intensity": "medium"}  # ET
}

# Intensity settings
INTENSITY_SETTINGS = {
    "high": {"interval": 30, "name": "🔥 HIGH (30s)", "color": 15548997},
    "medium": {"interval": 60, "name": "⚡ MEDIUM (60s)", "color": 16776960},
    "normal": {"interval": 300, "name": "💤 NORMAL (5min)", "color": 5763714}
}


def is_in_restock_window():
    """Check if current time is in any restock window."""
    now = datetime.now()
    hour = now.hour
    day = now.strftime("%a").lower()[:3]
    
    active = []
    for store, config in RESTOCK_WINDOWS.items():
        # For Pokemon Center, convert PT to ET
        store_hour = hour
        if store == "pokemoncenter":
            store_hour = (hour + 3) % 24
        
        if day in config["days"] and config["start"] <= store_hour < config["end"]:
            active.append({"store": store, "hours": config})
    
    return active


def run_restock_check():
    """Run a single restock check via web_search."""
    queries = [
        "Pokemon TCG restock Walmart in stock",
        "Pokemon TCG restock Target available today",
        "Pokemon Center restock Pokemon TCG",
        "Pokemon ETB in stock now"
    ]
    
    results = []
    seen = set()
    
    for query in queries[:2]:  # Limit queries to avoid rate limits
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
                        content = f"{item.get('title', '')} {item.get('description', '')}".lower()
                        if any(kw in content for kw in ["in stock", "available", "add to cart", "restock"]):
                            results.append({
                                "title": item.get("title", "")[:80],
                                "url": url,
                                "snippet": item.get("description", "")[:100]
                            })
        except Exception:
            pass
    
    return results


def send_alert(results: list, intensity: str):
    """Send restock alert to Discord."""
    if not results:
        return 0
    
    settings = INTENSITY_SETTINGS.get(intensity, INTENSITY_SETTINGS["normal"])
    
    embed = {
        "embeds": [{
            "title": f"🎴 RESTOCK ALERT ({settings['name']})",
            "color": settings["color"],
            "fields": [
                {"name": "Items Found", "value": str(len(results)), "inline": True},
                {"name": "Time", "value": datetime.now().strftime("%I:%M %p PT"), "inline": True},
                {"name": "Intensity", "value": settings["name"], "inline": True}
            ],
            "footer": {"text": "pokemon-auto-monitor"},
            "timestamp": datetime.now(timezone.utc).isoformat()
        }]
    }
    
    for item in results[:3]:
        embed["embeds"][0]["fields"].append({
            "name": f"📦 {item.get('title', 'Item')[:40]}...",
            "value": f"[Link]({item.get('url', '')})",
            "inline": False
        })
    
    try:
        resp = requests.post(DISCORD_WEBHOOK, json=embed, timeout=15)
        return len(results) if resp.status_code in [200, 204] else 0
    except Exception:
        return 0


def save_state(intensity: str, last_check: str):
    """Save current state to file."""
    os.makedirs(os.path.dirname(TELEMETRY_FILE), exist_ok=True)
    state = {
        "intensity": intensity,
        "last_check": last_check,
        "updated_at": datetime.now(timezone.utc).isoformat()
    }
    try:
        with open(TELEMETRY_FILE, 'w') as f:
            json.dump(state, f, indent=2)
    except Exception:
        pass


def intensity_changed(old_intensity: str, new_intensity: str) -> bool:
    """Check if intensity changed and send notification."""
    if old_intensity != new_intensity:
        windows = is_in_restock_window()
        status = f"Active windows: {', '.join([w['store'] for w in windows])}" if windows else "Quiet period"
        
        embed = {
            "embeds": [{
                "title": f"⚡ Intensity Changed: {INTENSITY_SETTINGS[new_intensity]['name']}",
                "color": INTENSITY_SETTINGS[new_intensity]["color"],
                "description": status,
                "fields": [
                    {"name": "Previous", "value": INTENSITY_SETTINGS[old_intensity]["name"], "inline": True},
                    {"name": "New", "value": INTENSITY_SETTINGS[new_intensity]["name"], "inline": True},
                    {"name": "Status", "value": status, "inline": False}
                ],
                "footer": {"text": "pokemon-auto-monitor"},
                "timestamp": datetime.now(timezone.utc).isoformat()
            }]
        }
        try:
            requests.post(DISCORD_WEBHOOK, json=embed, timeout=15)
        except Exception:
            pass
        return True
    return False


def run_auto_monitor(stop_event: Event):
    """Main auto-monitor loop."""
    current_intensity = "normal"
    last_check = None
    check_count = 0
    
    print("🎴 Pokemon TCG Auto Monitor")
    print("=" * 50)
    print("Auto-switching intensity based on restock windows")
    print("Press Ctrl+C to stop\n")
    
    while not stop_event.is_set():
        try:
            # Determine intensity based on restock windows
            active_windows = is_in_restock_window()
            
            if active_windows:
                # Use highest intensity among active windows
                new_intensity = "high" if any(w["hours"]["intensity"] == "high" for w in active_windows) else "medium"
                window_info = ", ".join([f"{w['store']}" for w in active_windows])
            else:
                new_intensity = "normal"
                window_info = "Quiet"
            
            # Check for intensity change
            if intensity_changed(current_intensity, new_intensity):
                current_intensity = new_intensity
                print(f"\n{'='*50}")
                print(f"⚡ SWITCHED TO: {INTENSITY_SETTINGS[current_intensity]['name']}")
                print(f"   {window_info}")
                print(f"{'='*50}\n")
            
            # Run check
            check_count += 1
            now = datetime.now().strftime("%I:%M:%S %p")
            print(f"[{now}] {INTENSITY_SETTINGS[current_intensity]['name']} - Check #{check_count}")
            
            results = run_restock_check()
            if results:
                sent = send_alert(results, current_intensity)
                if sent:
                    print(f"   🚨 SENT {sent} RESTOCK ALERT(S)!")
                    for r in results[:3]:
                        print(f"      - {r.get('title', '')[:50]}...")
            else:
                print(f"   ✅ No restocks")
            
            # Save state
            save_state(current_intensity, now)
            
            # Wait for next interval
            interval = INTENSITY_SETTINGS[current_intensity]["interval"]
            stop_event.wait(timeout=interval)
            
        except Exception as e:
            print(f"Error: {e}")
            time.sleep(10)
    
    print("\n🛑 Monitor stopped")


def main():
    parser = argparse.ArgumentParser(description="Pokemon TCG Auto Monitor")
    parser.add_argument("--daemon", action="store_true", help="Run as background daemon")
    parser.add_argument("--single-check", action="store_true", help="Run a single check and exit")
    args = parser.parse_args()
    
    stop_event = Event()
    
    # Handle signals
    def handle_signal(signum, frame):
        print("\n🛑 Stopping...")
        stop_event.set()
    
    signal.signal(signal.SIGINT, handle_signal)
    signal.signal(signal.SIGTERM, handle_signal)
    
    if args.daemon:
        # Run as background daemon
        pid = os.fork()
        if pid == 0:
            # Child process
            os.setsid()
            run_auto_monitor(stop_event)
            sys.exit(0)
        else:
            print(f"Started daemon (PID: {pid})")
            sys.exit(0)
    elif args.single_check:
        # Single check and exit
        active_windows = is_in_restock_window()
        if active_windows:
            new_intensity = "high" if any(w["hours"]["intensity"] == "high" for w in active_windows) else "medium"
        else:
            new_intensity = "normal"
        
        settings = INTENSITY_SETTINGS[new_intensity]
        now = datetime.now().strftime("%I:%M:%S %p")
        print(f"[{now}] {settings['name']} - Single check")
        
        results = run_restock_check()
        if results:
            sent = send_alert(results, new_intensity)
            if sent:
                print(f"🚨 SENT {sent} RESTOCK ALERT(S)!")
                for r in results[:3]:
                    print(f"   - {r.get('title', '')[:50]}...")
            else:
                print(f"   ❌ Alerts failed")
        else:
            print(f"   ✅ No restocks detected")
        
        # Exit after single check
        sys.exit(0)
    else:
        run_auto_monitor(stop_event)


if __name__ == "__main__":
    main()