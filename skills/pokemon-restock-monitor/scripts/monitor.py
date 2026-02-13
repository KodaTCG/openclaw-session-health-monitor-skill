#!/usr/bin/env python3
"""
Pokémon TCG Restock Monitor

Sends Discord alerts when Pokemon TCG restocks are detected.

This script is designed to be used within OpenClaw where web_search is available.
For standalone use, run via OpenClaw agent session.

Usage (within OpenClaw):
    # The agent can call check_for_restock() which uses web_search directly
    # Results are sent to Discord webhook

Usage (standalone):
    python3 monitor.py --test                    # Test Discord
    python3 monitor.py --status                  # Show configuration
"""

import os
import sys
import json
import requests
from datetime import datetime, timezone
from typing import List, Dict

# Config (env-only - no hardcoded secrets)
DISCORD_WEBHOOK = os.environ.get("DISCORD_WEBHOOK_URL", "")

# Keywords for restock detection
STOCK_KEYWORDS = ["in stock", "available", "add to cart", "restock", "back in stock"]
RETAILERS = ["Walmart", "Target", "Pokémon Center", "Pokemon Center"]


def check_for_restock_via_websearch(queries: List[str]) -> List[Dict]:
    """
    Check for restocks using OpenClaw's web_search tool.
    This only works when running within an OpenClaw agent session.
    
    The web_search tool (built into OpenClaw) provides Brave search results.
    """
    raise NotImplementedError(
        "web_search is only available within OpenClaw agent sessions. "
        "Use the OpenClaw agent to run restock checks, or call this script with --manual"
    )


def send_restock_alert(restock_data: dict, webhook_url: str = None):
    """
    Send restock alert to Discord.
    
    restock_data should contain:
    - title: Product/title
    - url: Purchase link
    - retailer: Store name
    - description: Additional details
    """
    webhook_url = webhook_url or DISCORD_WEBHOOK
    
    embed = {
        "embeds": [{
            "title": "🎴 Restock Alert!",
            "url": restock_data.get("url", ""),
            "color": 5763714,
            "fields": [
                {"name": "Store", "value": restock_data.get("retailer", "Unknown"), "inline": True},
                {"name": "Product", "value": restock_data.get("title", "Pokemon TCG")[:50], "inline": True},
                {"name": "Time", "value": datetime.now().strftime("%I:%M %p"), "inline": True},
            ],
            "description": restock_data.get("description", "")[:300],
            "footer": {"text": "pokemon-restock-monitor"},
            "timestamp": datetime.now(timezone.utc).isoformat()
        }]
    }
    
    try:
        resp = requests.post(webhook_url, json=embed, timeout=15)
        return resp.status_code in [200, 204]
    except Exception as e:
        print(f"Error sending to Discord: {e}")
        return False


def manual_check_and_alert(retailer: str, product: str, url: str, description: str = ""):
    """Manually trigger a restock alert."""
    print(f"\n📦 Manual Restock Alert")
    print(f"   Retailer: {retailer}")
    print(f"   Product: {product}")
    print(f"   URL: {url}")
    
    restock_data = {
        "title": product,
        "url": url,
        "retailer": retailer,
        "description": description
    }
    
    if send_restock_alert(restock_data):
        print("   ✅ Sent to Discord!")
    else:
        print("   ❌ Failed to send")


def test_discord():
    """Test Discord webhook."""
    test_embed = {
        "embeds": [{
            "title": "🧪 Restock Monitor Test",
            "description": "Pokemon TCG Restock Monitor is working",
            "color": 5763714,
            "fields": [
                {"name": "Status", "value": "Ready ✅", "inline": True},
                {"name": "Method", "value": "Discord Webhook", "inline": True},
                {"name": "Retailers", "value": "Walmart, Target, Pokemon Center", "inline": True}
            ],
            "footer": {"text": "Test • Feb 11, 2026"}
        }]
    }
    
    resp = requests.post(DISCORD_WEBHOOK, json=test_embed, timeout=10)
    print(f"Discord webhook: {'OK' if resp.status_code in [200, 204] else f'FAILED ({resp.status_code})'}")
    return resp.status_code in [200, 204]


def show_status():
    """Show configuration status."""
    print("🎴 Pokemon TCG Restock Monitor Status")
    print("=" * 50)
    print(f"Discord Webhook: {'✅ Configured' if DISCORD_WEBHOOK else '❌ Missing'}")
    print()


def main():
    parser = argparse.ArgumentParser(description="Pokemon TCG Restock Monitor")
    parser.add_argument("--test", action="store_true", help="Test Discord webhook")
    parser.add_argument("--status", action="store_true", help="Show status")
    parser.add_argument("--alert", nargs=4, metavar=("RETAILER", "PRODUCT", "URL", "DESC"),
                        help="Send manual alert: --alert Walmart 'Charizard ETB' 'https://...' 'In stock now!'")
    args = parser.parse_args()
    
    print("🎴 Pokemon TCG Restock Monitor")
    print("=" * 50)
    
    if args.status:
        show_status()
        return
    
    if args.test:
        test_discord()
        return
    
    if args.alert:
        retailer, product, url, desc = args.alert
        manual_check_and_alert(retailer, product, url, desc)
        return
    
    print("""
This monitor is designed to work within OpenClaw agent sessions
where web_search tool is available.

Usage:
  python3 monitor.py --test              # Test Discord
  python3 monitor.py --status            # Show status
  python3 monitor.py --alert RETAILER PRODUCT URL DESC   # Manual alert

For automated restock detection, use OpenClaw agent session with:
  - social_monitor for Twitter/X announcements
  - web_search for product searches
  - This monitor for Discord alerts
""")


if __name__ == "__main__":
    import argparse
    main()