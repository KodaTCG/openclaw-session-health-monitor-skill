#!/usr/bin/env python3
"""
Pokémon TCG Queue/Waiting Room Detector (Improved)

Detects actual queue/waiting room pages by checking page content.
Avoids false positives from URL pattern matching alone.

Usage:
    python3 queue_detector.py --check URL1 URL2
    python3 queue_detector.py --retailer walmart|target|pokemoncenter
    python3 queue_detector.py --fast          # Quick status check
"""

import os
import re
import sys
import json
import time
import argparse
import requests
from datetime import datetime, timezone
from typing import Optional, Dict, List

# Config (env-only - no hardcoded secrets)
DISCORD_WEBHOOK = os.environ.get("DISCORD_WEBHOOK_URL", "")

# Queue indicators - HIGH CONFIDENCE (actual queue text)
QUEUE_INDICATORS = [
    # Waiting room explicit
    "please wait while we process",
    "hold on, you're in a queue",
    "joining a waiting room",
    "your place in line",
    "estimated wait time",
    "position in queue",
    "you are now in the waiting room",
    "please remain on this page",
    "do not refresh",
    "wait for your turn",
    "queue position",
    "currently serving customers",
    "all agents are busy",
    
    # Checkout queue specific
    "cart is temporarily unavailable",
    "checkout is unavailable",
    "too many people shopping",
    "high demand",
    "volume is higher than normal",
    
    # Rate limit (likely queue precursor)
    "slow down",
    "too many requests",
    "429",
]

# Retailer queue URLs to check
RETAILER_QUEUE_URLS = {
    "walmart": [
        "https://www.walmart.com/spa",
        "https://www.walmart.com/checkout/cart",
    ],
    "target": [
        "https://www.target.com/_u",
        "https://www.target.com/checkout",
    ],
    "pokemoncenter": [
        "https://www.pokemoncenter.com/waiting-room",
        "https://www.pokemoncenter.com/cart",
    ]
}

# Restock window schedules (local time - Pacific)
RESTOCK_WINDOWS = {
    "walmart": {
        "days": ["tue", "wed", "thu", "fri"],  # Tue-Fri, Thu best
        "start": 7,   # 7 AM
        "end": 10,    # 10 AM
        "intensity": "high"  # Check every 1 minute
    },
    "target": {
        "days": ["mon", "wed", "fri"],  # Fri best, also Mon/Wed
        "start": 8,   # 8 AM
        "end": 11,    # 11 AM
        "intensity": "high"
    },
    "pokemoncenter": {
        "days": ["mon", "tue", "wed", "thu", "fri"],  # Any weekday
        "start": 10,  # 10 AM ET = 7 AM PT
        "end": 15,    # 3 PM ET = 12 PM PT
        "intensity": "medium"
    }
}


def is_in_restock_window(retailer: str) -> bool:
    """Check if current time is in restock window for retailer."""
    now = datetime.now()
    local_hour = now.hour
    
    # Convert PT to retailer's local time (approximate)
    # Walmart/Target use local store time
    # Pokemon Center uses ET
    
    config = RESTOCK_WINDOWS.get(retailer.lower())
    if not config:
        return False
    
    current_day = now.strftime("%a").lower()[:3]
    
    # For Pokemon Center, adjust for ET (add ~3 hours)
    if retailer.lower() == "pokemoncenter":
        local_hour = (local_hour + 3) % 24  # ET is ahead of PT
    
    return (
        current_day in config["days"] and
        config["start"] <= local_hour < config["end"]
    )


def get_check_interval(retailer: str) -> int:
    """Get check interval based on restock window."""
    if is_in_restock_window(retailer):
        return 60  # 1 minute during restock windows
    return 300  # 5 minutes otherwise


def fetch_page(url: str, timeout: int = 10) -> tuple:
    """Fetch page and return status + content."""
    try:
        resp = requests.get(url, timeout=timeout, allow_redirects=True)
        return resp.status_code, resp.text.lower(), resp.url
    except Exception as e:
        return 0, str(e), url


def detect_queue_actual(url: str, content: str, status_code: int) -> Optional[Dict]:
    """
    Detect queue by ACTUAL page content, not just URL patterns.
    Much more accurate, fewer false positives.
    """
    # First check status codes
    if status_code in [429, 503, 504]:
        return {
            "in_queue": True,
            "queue_type": "rate_limit",
            "retailer": detect_retailer(url),
            "url": url,
            "details": f"HTTP {status_code} - service unavailable"
        }
    
    # Check actual content for queue indicators
    content_lower = content.lower() if content else ""
    
    queue_score = 0
    detected_indicators = []
    
    for indicator in QUEUE_INDICATORS:
        if indicator.lower() in content_lower:
            queue_score += 1
            detected_indicators.append(indicator)
    
    # High confidence queue detection
    if queue_score >= 2:
        return {
            "in_queue": True,
            "queue_type": "waiting_room",
            "retailer": detect_retailer(url),
            "url": url,
            "details": f"Found {queue_score} queue indicators: {', '.join(detected_indicators[:3])}"
        }
    
    # Low confidence - might not be queue
    if queue_score == 1:
        return {
            "in_queue": True,
            "queue_type": "uncertain",
            "retailer": detect_retailer(url),
            "url": url,
            "details": f"Possible queue (1 indicator): {detected_indicators[0] if detected_indicators else 'unknown'}"
        }
    
    # No queue indicators found - check URL context
    if "cart" in url or "checkout" in url:
        return {
            "in_queue": False,
            "queue_type": "none",
            "retailer": detect_retailer(url),
            "url": url,
            "details": "No queue indicators found at checkout URL"
        }
    
    return None


def detect_retailer(url: str) -> str:
    """Detect retailer from URL."""
    url_lower = url.lower()
    if "walmart" in url_lower:
        return "Walmart"
    if "target" in url_lower:
        return "Target"
    if "pokemoncenter" in url_lower:
        return "Pokémon Center"
    return "Unknown"


def check_url(url: str) -> Optional[Dict]:
    """Check a single URL for queue."""
    status_code, content, final_url = fetch_page(url)
    result = detect_queue_actual(final_url, content, status_code)
    if result:
        result["checked_url"] = url
    return result


def check_retailer_urls(retailer: str) -> List[Dict]:
    """Check all URLs for a retailer."""
    urls = RETAILER_QUEUE_URLS.get(retailer.lower(), [])
    results = []
    
    for url in urls:
        result = check_url(url)
        if result:
            results.append(result)
    
    return results


def format_queue_result(results: List[Dict]) -> str:
    """Format queue check results for display."""
    if not results:
        return "✅ No queues detected"
    
    output = []
    for r in results:
        status = "🚶" if r.get("in_queue") else "✅"
        emoji_map = {"waiting_room": "🛋️", "rate_limit": "⚠️", "uncertain": "🤔", "none": "✅"}
        emoji = emoji_map.get(r.get("queue_type"), "🚶")
        
        output.append(f"{status} {r.get('retailer', 'Store')}: {emoji} {r.get('details', 'Unknown')}")
    
    return "\n".join(output)


def send_queue_alert(results: List[Dict]):
    """Send queue alert to Discord."""
    if not results:
        return
    
    in_queue = [r for r in results if r.get("in_queue")]
    if not in_queue:
        return
    
    color = 16776960 if any(r.get("queue_type") == "uncertain" for r in in_queue) else 15548997
    
    embed = {
        "embeds": [{
            "title": "🚶 Queue Alert",
            "color": color,
            "fields": [
                {"name": "Queues Found", "value": str(len(in_queue)), "inline": True},
                {"name": "Time", "value": datetime.now().strftime("%I:%M %p"), "inline": True}
            ],
            "footer": {"text": "pokemon-queue-detector"},
            "timestamp": datetime.now(timezone.utc).isoformat()
        }]
    }
    
    for r in in_queue[:5]:
        emoji_map = {"waiting_room": "🛋️", "rate_limit": "⚠️", "uncertain": "🤔"}
        embed["embeds"][0]["fields"].append({
            "name": f"{emoji_map.get(r.get('queue_type'), '🚶')} {r.get('retailer', 'Store')}",
            "value": f"{r.get('details', 'Queue detected')}",
            "inline": False
        })
    
    try:
        resp = requests.post(DISCORD_WEBHOOK, json=embed, timeout=15)
        return resp.status_code in [200, 204]
    except Exception:
        return False


def run_check(urls: List[str] = None, retailer: str = None, fast: bool = False):
    """Run queue check."""
    results = []
    
    if urls:
        for url in urls:
            r = check_url(url)
            if r:
                results.append(r)
    elif retailer:
        results = check_retailer_urls(retailer)
    else:
        # Check all retailers
        for retail in ["walmart", "target", "pokemoncenter"]:
            results.extend(check_retailer_urls(retail))
    
    # Display results
    print("\n🚶 Queue Detector Results")
    print("=" * 50)
    print(format_queue_result(results))
    
    # Send to Discord if not fast mode
    if not fast and results:
        if send_queue_alert(results):
            print("\n✅ Alerts sent to Discord")
    
    return results


def show_schedule():
    """Show current restock schedule."""
    print("\n📅 Restock Windows (PT)")
    print("=" * 50)
    
    for retailer, config in RESTOCK_WINDOWS.items():
        status = "🔥 ACTIVE" if is_in_restock_window(retailer) else "💤 Quiet"
        interval = get_check_interval(retailer)
        
        if config["days"]:
            days = ", ".join([d.capitalize() for d in config["days"]])
        else:
            days = "Every day"
        
        print(f"\n{retailer.title()}:")
        print(f"   Days: {days}")
        print(f"   Time: {config['start']} AM - {config['end']} AM PT")
        print(f"   Check: Every {interval}s")
        print(f"   Status: {status}")


def main():
    parser = argparse.ArgumentParser(description="Pokemon TCG Queue Detector")
    parser.add_argument("--check", nargs="+", help="URL(s) to check")
    parser.add_argument("--retailer", choices=["walmart", "target", "pokemoncenter"], help="Check retailer")
    parser.add_argument("--fast", action="store_true", help="Fast mode (skip Discord)")
    parser.add_argument("--schedule", action="store_true", help="Show restock schedule")
    parser.add_argument("--test", action="store_true", help="Test Discord webhook")
    args = parser.parse_args()
    
    print("🚶 Pokemon TCG Queue Detector")
    print("=" * 50)
    
    if args.test:
        test_embed = {
            "embeds": [{
                "title": "🧪 Queue Detector Test",
                "color": 5793266,
                "footer": {"text": "Test • Feb 11, 2026"}
            }]
        }
        resp = requests.post(DISCORD_WEBHOOK, json=test_embed, timeout=10)
        print(f"Discord: {'OK' if resp.status_code in [200, 204] else 'FAILED'}")
        return
    
    if args.schedule:
        show_schedule()
        return
    
    if args.check or args.retailer:
        run_check(urls=args.check, retailer=args.retailer, fast=args.fast)
        return
    
    # Default: check all
    run_check(fast=args.fast)


if __name__ == "__main__":
    main()