#!/usr/bin/env python3
"""
TCG Grading Opportunities Scanner
Scans watchlists to find best grading opportunities
"""

import os
import sys
import json
import requests
import time
from datetime import datetime
from typing import List, Dict

# Import from grading_roi
sys.path.insert(0, os.path.dirname(__file__))
from grading_roi import get_card_prices, calculate_roi, GRADING_TIERS

# Config
DISCORD_WEBHOOK = os.environ.get("DISCORD_WEBHOOK_URL", "")
WORKSPACE = "/home/profeeder/.openclaw/workspace"

# Watchlists to scan
WATCHLISTS = [
    {
        "name": "Pokémon Hot Cards",
        "type": "pokemon",
        "cards": [
            "Cynthia's Garchomp ex SIR",
            "Charizard VMAX",
            "Umbreon VMAX alt art",
            "Moonbreon",
            "Mew VMAX alt art",
            "Rayquaza VMAX alt art",
            "Giratina VSTAR alt art",
            "Pikachu VMAX",
        ]
    },
    {
        "name": "MTG Reserved List",
        "type": "mtg",
        "cards": [
            "Gaea's Cradle",
            "Lion's Eye Diamond",
            "Wheel of Fortune",
            "Mox Diamond",
        ]
    }
]


def scan_card(card_name: str, card_type: str) -> Dict:
    """Scan a single card for grading opportunity."""
    print(f"\n🔍 Scanning: {card_name} ({card_type})")
    
    try:
        prices = get_card_prices(card_name, card_type)
        
        if not prices["raw"] or not prices.get("PSA 10"):
            print(f"  ⚠️  Insufficient price data")
            return None
        
        # Calculate best tier ROI
        best_roi = -999
        best_tier_name = None
        
        for tier_name in GRADING_TIERS.keys():
            roi_data = calculate_roi(prices, tier_name)
            if roi_data["expected_roi"] > best_roi:
                best_roi = roi_data["expected_roi"]
                best_tier_name = tier_name
        
        # Calculate raw→graded gap
        gap = prices["PSA 10"] - prices["raw"]
        gap_percent = (gap / prices["raw"]) * 100 if prices["raw"] > 0 else 0
        
        result = {
            "card_name": card_name,
            "card_type": card_type,
            "raw_price": prices["raw"],
            "psa10_price": prices["PSA 10"],
            "gap": gap,
            "gap_percent": gap_percent,
            "expected_roi": best_roi,
            "best_tier": best_tier_name
        }
        
        print(f"  ✅ Gap: ${gap:.2f} ({gap_percent:.1f}%) | Expected ROI: {best_roi:.1f}%")
        return result
        
    except Exception as e:
        print(f"  ❌ Error scanning {card_name}: {e}")
        return None


def scan_all_watchlists() -> List[Dict]:
    """Scan all watchlists and return opportunities."""
    print(f"\n{'='*60}")
    print(f"TCG GRADING OPPORTUNITIES SCANNER")
    print(f"{'='*60}")
    
    opportunities = []
    
    for watchlist in WATCHLISTS:
        print(f"\n📋 Scanning watchlist: {watchlist['name']}")
        print(f"   Type: {watchlist['type'].upper()}")
        
        for card_name in watchlist["cards"]:
            result = scan_card(card_name, watchlist["type"])
            if result and result["expected_roi"] > 10:  # Only include if ROI > 10%
                opportunities.append(result)
            
            time.sleep(2)  # Rate limit between cards
    
    return opportunities


def send_weekly_report(opportunities: List[Dict]):
    """Send weekly grading opportunities report to Discord."""
    if not DISCORD_WEBHOOK or not opportunities:
        print("\n⚠️  No opportunities or webhook not configured")
        return
    
    # Sort by expected ROI
    opportunities = sorted(opportunities, key=lambda x: x["expected_roi"], reverse=True)
    top_5 = opportunities[:5]
    
    # Build embed
    description = f"**Top {len(top_5)} grading opportunities this week**\n\n"
    
    fields = []
    for i, opp in enumerate(top_5, 1):
        # Determine emoji
        if opp["expected_roi"] > 30:
            emoji = "🟢"
        elif opp["expected_roi"] > 10:
            emoji = "🟡"
        else:
            emoji = "⚪"
        
        field_value = (
            f"**Raw:** ${opp['raw_price']:.2f} → **PSA 10:** ${opp['psa10_price']:.2f}\n"
            f"**Gap:** ${opp['gap']:.2f} ({opp['gap_percent']:.1f}%)\n"
            f"**Expected ROI:** {opp['expected_roi']:.1f}%\n"
            f"**Best Service:** {opp['best_tier']}"
        )
        
        fields.append({
            "name": f"{emoji} #{i}: {opp['card_name']} ({opp['card_type'].upper()})",
            "value": field_value,
            "inline": False
        })
    
    embed = {
        "title": "📊 Weekly Grading Opportunities Report",
        "description": description,
        "color": 0x9B59B6,  # Purple
        "fields": fields,
        "footer": {
            "text": f"Scanned {len(opportunities)} cards • {datetime.now().strftime('%b %d, %Y')}"
        }
    }
    
    payload = {"embeds": [embed]}
    
    try:
        resp = requests.post(DISCORD_WEBHOOK, json=payload, timeout=10)
        if resp.status_code == 204:
            print("\n✅ Weekly report sent to Discord")
        else:
            print(f"\n⚠️  Discord error: {resp.status_code}")
    except Exception as e:
        print(f"\n❌ Discord send failed: {e}")


def main():
    """Main entry point."""
    # Scan all watchlists
    opportunities = scan_all_watchlists()
    
    print(f"\n{'='*60}")
    print(f"SCAN COMPLETE")
    print(f"Found {len(opportunities)} opportunities with >10% ROI")
    print(f"{'='*60}\n")
    
    # Send report
    if opportunities:
        send_weekly_report(opportunities)
    else:
        print("No grading opportunities found this week.")


if __name__ == "__main__":
    main()
