#!/usr/bin/env python3
"""
TCG Set Release Price Tracker
- Tracks prices for chase cards from new sets
- Detects price floor (when to buy)
- Sends Discord alerts with BUY/WAIT signals
"""

import os
import sys
import json
import re
import requests
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional

# Config
DISCORD_WEBHOOK = os.environ.get("DISCORD_WEBHOOK_URL", "")
BRAVE_API_KEY = os.environ.get("BRAVE_API_KEY", "")
PRICE_DATA_FILE = os.path.join(os.path.dirname(__file__), "price_data.json")

# Tracked cards (add new sets here)
TRACKED_CARDS = [
    # Pokémon - Mega Evolution: Ascended Heroes
    {
        "card_name": "Cynthia's Garchomp ex",
        "set": "Mega Evolution: Ascended Heroes",
        "rarity": "SIR",
        "game": "pokemon",
        "release_date": "2026-01-30"
    },
    {
        "card_name": "Umbreon VMAX",
        "set": "Mega Evolution: Ascended Heroes",
        "rarity": "Rainbow Rare",
        "game": "pokemon",
        "release_date": "2026-01-30"
    },
    # Pokémon - Destined Rivals
    {
        "card_name": "Lillie's Clefairy ex",
        "set": "Destined Rivals",
        "rarity": "SIR",
        "game": "pokemon",
        "release_date": "2025-10-03"
    },
    # MTG - Aetherdrift
    {
        "card_name": "Sheoldred, the Apocalypse",
        "set": "Dominaria United",
        "rarity": "Mythic",
        "game": "mtg",
        "release_date": "2026-02-14"
    },
    {
        "card_name": "The One Ring",
        "set": "The Lord of the Rings: Tales of Middle-earth",
        "rarity": "Mythic",
        "game": "mtg",
        "release_date": "2023-06-23"
    }
]


def load_price_data() -> dict:
    """Load historical price data."""
    if os.path.exists(PRICE_DATA_FILE):
        with open(PRICE_DATA_FILE, 'r') as f:
            return json.load(f)
    return {}


def save_price_data(data: dict):
    """Save price data to file."""
    with open(PRICE_DATA_FILE, 'w') as f:
        json.dump(data, f, indent=2)


def make_card_key(card: dict) -> str:
    """Generate unique key for a card."""
    name_slug = card["card_name"].lower().replace(" ", "-").replace("'", "")
    rarity_slug = card["rarity"].lower().replace(" ", "-")
    return f"{name_slug}-{rarity_slug}"


def brave_search(query: str, count: int = 5) -> dict:
    """Search using Brave API."""
    url = "https://api.search.brave.com/res/v1/web/search"
    headers = {
        "Accept": "application/json",
        "X-Subscription-Token": BRAVE_API_KEY
    }
    params = {"q": query, "count": count}
    
    try:
        resp = requests.get(url, headers=headers, params=params, timeout=15)
        return resp.json() if resp.status_code == 200 else {}
    except:
        return {}


def fetch_pokemon_price(card_name: str, set_name: str, rarity: str) -> Optional[float]:
    """Fetch Pokémon card price from eBay sold listings."""
    query = f"{card_name} {set_name} {rarity} pokemon sold"
    search_url = f"https://www.ebay.com/sch/i.html?_nkw={requests.utils.quote(query)}&LH_SOLD=1&LH_COMPLETE=1"
    
    try:
        resp = requests.get(search_url, timeout=15, headers={"User-Agent": "Mozilla/5.0"})
        html = resp.text
        
        # Extract prices
        prices = re.findall(r'\$(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)', html)
        if not prices:
            return None
        
        clean_prices = [float(p.replace(',', '')) for p in prices]
        # Filter outliers (keep prices in reasonable range)
        clean_prices = [p for p in clean_prices if 5 < p < 1000]
        
        if clean_prices:
            # Return median price
            clean_prices.sort()
            return clean_prices[len(clean_prices) // 2]
    except Exception as e:
        print(f"Error fetching Pokémon price: {e}", file=sys.stderr)
    
    return None


def fetch_mtg_price(card_name: str) -> Optional[float]:
    """Fetch MTG card price from Scryfall."""
    url = f"https://api.scryfall.com/cards/named?exact={requests.utils.quote(card_name)}"
    
    try:
        resp = requests.get(url, timeout=10)
        if resp.status_code == 200:
            data = resp.json()
            price = float(data.get("prices", {}).get("usd") or 0)
            return price if price > 0 else None
    except Exception as e:
        print(f"Error fetching MTG price: {e}", file=sys.stderr)
    
    return None


def calculate_price_trend(prices: dict) -> dict:
    """
    Calculate price trend and detect floor.
    Returns trend analysis dict.
    """
    if not prices or len(prices) < 2:
        # First day tracking
        latest_price = list(prices.values())[0] if prices else 0
        return {
            "status": "new",
            "signal": "🆕",
            "message": "New tracking",
            "color": 0x3498DB,
            "change_pct": 0,
            "stable_days": 0,
            "current_price": latest_price
        }
    
    dates = sorted(prices.keys())
    today = dates[-1]
    yesterday = dates[-2] if len(dates) >= 2 else None
    
    current_price = prices[today]
    
    if yesterday:
        prev_price = prices[yesterday]
        change_pct = ((current_price - prev_price) / prev_price) * 100
    else:
        change_pct = 0
    
    # Check stability (last 3 days within 2% range)
    stable_days = 0
    if len(dates) >= 3:
        recent_prices = [prices[d] for d in dates[-3:]]
        price_range = max(recent_prices) - min(recent_prices)
        avg_price = sum(recent_prices) / len(recent_prices)
        stability_pct = (price_range / avg_price) * 100
        
        if stability_pct < 2.0:
            stable_days = 3
    
    # Determine status
    if change_pct <= -5.0:
        status = "falling"
        signal = "⚠️"
        message = "Still falling — WAIT"
        color = 0xE74C3C  # Red
    elif -5.0 < change_pct < -2.0:
        status = "declining"
        signal = "📉"
        message = "Declining — Monitor closely"
        color = 0xF39C12  # Yellow
    elif -2.0 <= change_pct <= 2.0:
        if stable_days >= 3:
            status = "floor_hit"
            signal = "✅"
            message = "FLOOR HIT — BUY WINDOW OPEN"
            color = 0x2ECC71  # Green
        else:
            status = "stabilizing"
            signal = "🟡"
            message = "Stabilizing — Wait 1-2 more days"
            color = 0xF39C12  # Yellow
    else:  # change_pct > 2.0
        status = "recovering"
        signal = "📈"
        message = "Recovering — May have missed floor"
        color = 0x3498DB  # Blue
    
    return {
        "status": status,
        "signal": signal,
        "message": message,
        "color": color,
        "change_pct": round(change_pct, 1),
        "stable_days": stable_days,
        "current_price": current_price
    }


def send_discord_report(cards_analysis: list):
    """Send daily price tracker report to Discord."""
    if not DISCORD_WEBHOOK:
        print("No Discord webhook configured", file=sys.stderr)
        return
    
    # Group by status
    floor_hit = [c for c in cards_analysis if c["trend"]["status"] == "floor_hit"]
    falling = [c for c in cards_analysis if c["trend"]["status"] == "falling"]
    declining = [c for c in cards_analysis if c["trend"]["status"] == "declining"]
    recovering = [c for c in cards_analysis if c["trend"]["status"] == "recovering"]
    
    # Build description
    description = ""
    
    if floor_hit:
        description += "**🟢 BUY SIGNALS (Floor Hit):**\n"
        for card in floor_hit:
            description += f"• **{card['card_name']}** ({card['rarity']}) — "
            description += f"${card['trend']['current_price']:.2f} "
            description += f"(stable {card['trend']['stable_days']} days) ← **BUY NOW**\n"
        description += "\n"
    
    if falling:
        description += "**⚠️ STILL FALLING (Wait):**\n"
        for card in falling:
            description += f"• **{card['card_name']}** — "
            description += f"${card['trend']['current_price']:.2f} "
            description += f"(↓{abs(card['trend']['change_pct'])}% today)\n"
        description += "\n"
    
    if declining:
        description += "**📉 DECLINING (Monitor):**\n"
        for card in declining:
            description += f"• **{card['card_name']}** — "
            description += f"${card['trend']['current_price']:.2f} "
            description += f"(↓{abs(card['trend']['change_pct'])}% today)\n"
        description += "\n"
    
    if recovering:
        description += "**📈 RECOVERING (Missed Floor?):**\n"
        for card in recovering:
            description += f"• **{card['card_name']}** — "
            description += f"${card['trend']['current_price']:.2f} "
            description += f"(↑{card['trend']['change_pct']}% today)\n"
        description += "\n"
    
    # Determine overall color
    if floor_hit:
        color = 0x2ECC71
    elif falling:
        color = 0xE74C3C
    else:
        color = 0xF39C12
    
    embed = {
        "embeds": [{
            "title": "🎴 TCG Price Tracker — Daily Report",
            "description": description.strip() if description else "No significant price movements today.",
            "color": color,
            "footer": {
                "text": f"eBay/Scryfall • {datetime.now().strftime('%b %d, %Y')}"
            },
            "timestamp": datetime.utcnow().isoformat()
        }]
    }
    
    try:
        resp = requests.post(DISCORD_WEBHOOK, json=embed, timeout=10)
        if resp.status_code == 204:
            print(f"✅ Report sent to Discord ({len(cards_analysis)} cards)")
        else:
            print(f"❌ Discord error: {resp.status_code}", file=sys.stderr)
    except Exception as e:
        print(f"❌ Error sending to Discord: {e}", file=sys.stderr)


def main():
    """Main execution."""
    print(f"🎴 TCG Price Tracker — {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Load existing data
    price_data = load_price_data()
    today = datetime.now().strftime("%Y-%m-%d")
    
    cards_analysis = []
    
    # Fetch current prices
    for card in TRACKED_CARDS:
        card_key = make_card_key(card)
        print(f"Tracking {card['card_name']} ({card['game'].upper()})...", end=" ")
        
        # Fetch price
        if card["game"] == "pokemon":
            price = fetch_pokemon_price(card["card_name"], card["set"], card["rarity"])
        else:
            price = fetch_mtg_price(card["card_name"])
        
        if price is None:
            print("❌ No price data")
            continue
        
        # Initialize card data if needed
        if card_key not in price_data:
            price_data[card_key] = {
                "card_name": card["card_name"],
                "set": card["set"],
                "rarity": card["rarity"],
                "game": card["game"],
                "release_date": card["release_date"],
                "prices": {}
            }
        
        # Store today's price
        price_data[card_key]["prices"][today] = price
        
        # Calculate trend
        trend = calculate_price_trend(price_data[card_key]["prices"])
        
        # Mark floor detection
        if trend.get("status") == "floor_hit" and "floor_detected" not in price_data[card_key]:
            price_data[card_key]["floor_detected"] = today
            price_data[card_key]["floor_price"] = price
        
        # Build analysis
        cards_analysis.append({
            "card_name": card["card_name"],
            "set": card["set"],
            "rarity": card["rarity"],
            "game": card["game"],
            "trend": trend
        })
        
        print(f"✅ ${price:.2f} ({trend['signal']} {trend['status']})")
        
        # Rate limit
        time.sleep(0.2)
    
    # Save updated data
    save_price_data(price_data)
    
    # Send report
    if cards_analysis:
        send_discord_report(cards_analysis)
    else:
        print("⚠️ No data to report")
    
    print(f"✅ Complete — {len(cards_analysis)} cards tracked")


if __name__ == "__main__":
    main()
