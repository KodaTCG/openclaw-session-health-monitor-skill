#!/usr/bin/env python3
"""
Japanese ↔ English Price Gap Monitor
Tracks price differences between JP and EN Pokémon TCG cards
"""

import os
import sys
import json
import re
import requests
import time
from datetime import datetime
from typing import Dict, List, Optional
from statistics import median

# Config
DISCORD_WEBHOOK = os.environ.get("DISCORD_WEBHOOK_URL", "")
BRAVE_API_KEY = os.environ.get("BRAVE_API_KEY", "")

# History file
HISTORY_FILE = os.path.join(os.path.dirname(__file__), "gap_history.json")

# Watchlist of high-value cards
WATCHLIST = [
    "Charizard VMAX",
    "Pikachu VMAX",
    "Umbreon VMAX alt art",
    "Moonbreon",
    "Mew VMAX alt art",
    "Rayquaza VMAX alt art",
    "Giratina VSTAR alt art",
    "Cynthia's Garchomp ex SIR",
]

# Grading costs (for Grab & Slab calculation)
GRADING_COST = 35  # PSA Value
SHIPPING_COST = 10


def fetch_ebay_sold_prices(query: str, max_results: int = 20) -> List[float]:
    """Fetch eBay sold listings and extract prices."""
    query_encoded = query.replace(" ", "+")
    url = f"https://www.ebay.com/sch/i.html?_nkw={query_encoded}&LH_Sold=1&LH_Complete=1&_sop=13"
    
    try:
        headers = {"User-Agent": "Mozilla/5.0 (compatible; OpenClaw/1.0)"}
        resp = requests.get(url, headers=headers, timeout=15)
        html = resp.text
        
        # Extract prices
        prices = re.findall(r'\$(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)', html)
        prices = [float(p.replace(',', '')) for p in prices]
        
        # Filter outliers (remove top/bottom 10%)
        if len(prices) > 10:
            prices = sorted(prices)
            cut = len(prices) // 10
            prices = prices[cut:-cut] if cut > 0 else prices
        
        return prices[:max_results]
    except Exception as e:
        print(f"eBay fetch error: {e}")
        return []


def get_card_prices(card_name: str) -> Dict:
    """Get JP and EN prices for a card (raw + PSA 10)."""
    print(f"\n🔍 Fetching prices for: {card_name}")
    
    prices = {
        "card_name": card_name,
        "en_raw": None,
        "jp_raw": None,
        "en_psa10": None,
        "jp_psa10": None,
        "timestamp": datetime.now().isoformat()
    }
    
    # EN Raw
    print(f"  🔎 EN raw...")
    en_raw_query = f"{card_name} english pokemon -psa -bgs -cgc -graded"
    en_raw_prices = fetch_ebay_sold_prices(en_raw_query)
    time.sleep(1)
    
    if en_raw_prices:
        prices["en_raw"] = median(en_raw_prices)
        print(f"    ✅ ${prices['en_raw']:.2f} (n={len(en_raw_prices)})")
    else:
        print(f"    ⚠️  No data")
    
    # JP Raw
    print(f"  🔎 JP raw...")
    jp_raw_query = f"{card_name} japanese pokemon -psa -bgs -cgc -graded"
    jp_raw_prices = fetch_ebay_sold_prices(jp_raw_query)
    time.sleep(1)
    
    if jp_raw_prices:
        prices["jp_raw"] = median(jp_raw_prices)
        print(f"    ✅ ${prices['jp_raw']:.2f} (n={len(jp_raw_prices)})")
    else:
        print(f"    ⚠️  No data")
    
    # EN PSA 10
    print(f"  🔎 EN PSA 10...")
    en_psa10_query = f"{card_name} PSA 10 english"
    en_psa10_prices = fetch_ebay_sold_prices(en_psa10_query)
    time.sleep(1)
    
    if en_psa10_prices:
        prices["en_psa10"] = median(en_psa10_prices)
        print(f"    ✅ ${prices['en_psa10']:.2f} (n={len(en_psa10_prices)})")
    else:
        print(f"    ⚠️  No data")
    
    # JP PSA 10
    print(f"  🔎 JP PSA 10...")
    jp_psa10_query = f"{card_name} PSA 10 japanese"
    jp_psa10_prices = fetch_ebay_sold_prices(jp_psa10_query)
    time.sleep(1)
    
    if jp_psa10_prices:
        prices["jp_psa10"] = median(jp_psa10_prices)
        print(f"    ✅ ${prices['jp_psa10']:.2f} (n={len(jp_psa10_prices)})")
    else:
        print(f"    ⚠️  No data")
    
    return prices


def calculate_gaps(prices: Dict) -> Dict:
    """Calculate price gaps and Grab & Slab metrics."""
    result = {
        "card_name": prices["card_name"],
        "raw_gap_pct": None,
        "raw_gap_usd": None,
        "psa10_gap_pct": None,
        "psa10_gap_usd": None,
        "jp_value_retention": None,
        "grab_slab_profit": None,
        "grab_slab_roi": None,
        "signal": None,
        "verdict": None
    }
    
    # Raw gap
    if prices["en_raw"] and prices["jp_raw"]:
        result["raw_gap_usd"] = prices["en_raw"] - prices["jp_raw"]
        result["raw_gap_pct"] = (result["raw_gap_usd"] / prices["en_raw"]) * 100
    
    # PSA 10 gap
    if prices["en_psa10"] and prices["jp_psa10"]:
        result["psa10_gap_usd"] = prices["en_psa10"] - prices["jp_psa10"]
        result["psa10_gap_pct"] = (result["psa10_gap_usd"] / prices["en_psa10"]) * 100
        result["jp_value_retention"] = (prices["jp_psa10"] / prices["en_psa10"]) * 100
    
    # Grab & Slab calculation
    if prices["jp_raw"] and prices["jp_psa10"]:
        investment = prices["jp_raw"] + GRADING_COST + SHIPPING_COST
        proceeds = prices["jp_psa10"]
        result["grab_slab_profit"] = proceeds - investment
        result["grab_slab_roi"] = (result["grab_slab_profit"] / investment) * 100 if investment > 0 else 0
    
    # Signal (based on raw gap)
    if result["raw_gap_pct"]:
        if result["raw_gap_pct"] > 50:
            result["signal"] = "🔥 HOT GAP"
        elif result["raw_gap_pct"] > 30:
            result["signal"] = "📊 MODERATE"
        else:
            result["signal"] = "⚖️ NARROW"
    
    # Verdict (based on Grab & Slab ROI)
    if result["grab_slab_roi"]:
        if result["grab_slab_roi"] > 50:
            result["verdict"] = "✅ BUY JP"
        elif result["grab_slab_roi"] > 25:
            result["verdict"] = "⚠️ CONSIDER"
        else:
            result["verdict"] = "❌ SKIP"
    
    return result


def load_history() -> Dict:
    """Load historical gap data."""
    if os.path.exists(HISTORY_FILE):
        try:
            with open(HISTORY_FILE, 'r') as f:
                return json.load(f)
        except:
            return {}
    return {}


def save_history(history: Dict):
    """Save historical gap data."""
    try:
        with open(HISTORY_FILE, 'w') as f:
            json.dump(history, f, indent=2)
    except Exception as e:
        print(f"Error saving history: {e}")


def get_trend(card_name: str, current_gap: float, history: Dict) -> str:
    """Determine trend (widening/narrowing/stable)."""
    if card_name not in history:
        return "→ NEW"
    
    last_record = history[card_name][-1] if history[card_name] else None
    if not last_record or "raw_gap_pct" not in last_record:
        return "→ NEW"
    
    last_gap = last_record["raw_gap_pct"]
    change = current_gap - last_gap
    
    if abs(change) < 5:
        return "→ STABLE"
    elif change > 0:
        return f"↗️ WIDENING (+{change:.1f}%)"
    else:
        return f"↘️ NARROWING ({change:.1f}%)"


def send_discord_report(analysis: List[Dict], history: Dict):
    """Send gap analysis report to Discord."""
    if not DISCORD_WEBHOOK or not analysis:
        return
    
    # Sort by raw gap percentage
    analysis = sorted(analysis, key=lambda x: x.get("raw_gap_pct") or 0, reverse=True)
    
    embeds = []
    
    for data in analysis:
        if not data.get("raw_gap_pct"):
            continue  # Skip if insufficient data
        
        card_name = data["card_name"]
        
        # Determine color based on signal
        if "HOT" in data["signal"]:
            color = 0x2ECC71  # Green
        elif "MODERATE" in data["signal"]:
            color = 0xF39C12  # Yellow
        else:
            color = 0xE74C3C  # Red
        
        # Build fields
        fields = [
            {
                "name": "📊 Raw Prices",
                "value": f"EN: ${data.get('en_raw', 0):.2f}\nJP: ${data.get('jp_raw', 0):.2f}\nGap: {data['raw_gap_pct']:.1f}% ({data['signal']})",
                "inline": True
            }
        ]
        
        if data.get("en_psa10") and data.get("jp_psa10"):
            fields.append({
                "name": "💎 PSA 10 Prices",
                "value": f"EN: ${data['en_psa10']:.2f}\nJP: ${data['jp_psa10']:.2f}\nJP Retention: {data['jp_value_retention']:.1f}%",
                "inline": True
            })
        
        if data.get("grab_slab_roi") is not None:
            fields.append({
                "name": "💰 Grab & Slab",
                "value": f"Investment: ${data.get('jp_raw', 0) + GRADING_COST + SHIPPING_COST:.2f}\nProfit: ${data['grab_slab_profit']:.2f}\nROI: {data['grab_slab_roi']:.1f}%\n**{data['verdict']}**",
                "inline": False
            })
        
        # Trend
        trend = get_trend(card_name, data["raw_gap_pct"], history)
        fields.append({
            "name": "📈 Trend",
            "value": trend,
            "inline": False
        })
        
        embed = {
            "title": f"🎴 {card_name}",
            "color": color,
            "fields": fields,
            "timestamp": datetime.now().isoformat()
        }
        
        embeds.append(embed)
    
    # Split into batches of 10 (Discord limit)
    for i in range(0, len(embeds), 10):
        batch = embeds[i:i+10]
        payload = {
            "content": "**📊 JP ↔ EN Price Gap Report**" if i == 0 else None,
            "embeds": batch
        }
        
        try:
            resp = requests.post(DISCORD_WEBHOOK, json=payload, timeout=10)
            if resp.status_code == 204:
                print(f"✅ Sent batch {i//10 + 1} to Discord")
            else:
                print(f"⚠️  Discord error: {resp.status_code}")
            time.sleep(1)  # Rate limit between batches
        except Exception as e:
            print(f"❌ Discord send failed: {e}")


def monitor_gaps(watchlist: List[str] = None):
    """Monitor JP/EN gaps for watchlist."""
    if watchlist is None:
        watchlist = WATCHLIST
    
    print(f"\n{'='*60}")
    print(f"JP ↔ EN PRICE GAP MONITOR")
    print(f"{'='*60}")
    
    # Load history
    history = load_history()
    
    analysis = []
    
    for card_name in watchlist:
        print(f"\n{'─'*60}")
        
        # Fetch prices
        prices = get_card_prices(card_name)
        
        # Calculate gaps
        gaps = calculate_gaps(prices)
        
        # Store in analysis
        analysis.append(gaps)
        
        # Update history
        if card_name not in history:
            history[card_name] = []
        
        history[card_name].append({
            "timestamp": prices["timestamp"],
            "raw_gap_pct": gaps.get("raw_gap_pct"),
            "psa10_gap_pct": gaps.get("psa10_gap_pct"),
            "grab_slab_roi": gaps.get("grab_slab_roi")
        })
        
        # Keep only last 52 weeks of history
        history[card_name] = history[card_name][-52:]
        
        time.sleep(2)  # Rate limit between cards
    
    # Save history
    save_history(history)
    
    # Send to Discord
    send_discord_report(analysis, history)
    
    print(f"\n{'='*60}")
    print(f"MONITORING COMPLETE")
    print(f"{'='*60}\n")


def main():
    """Main entry point."""
    if len(sys.argv) > 1:
        # Monitor specific card
        card_name = sys.argv[1]
        monitor_gaps([card_name])
    else:
        # Monitor full watchlist
        monitor_gaps()


if __name__ == "__main__":
    main()
