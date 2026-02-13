#!/usr/bin/env python3
"""
MTG Market Monitor
- Tracks prices for 15 high-value MTG cards
- Fetches data from Scryfall API (free, no key needed)
- Sends daily market report to Discord
- BUY/HOLD/SELL signals based on price trends
"""

import os
import sys
import json
import time
import requests
from datetime import datetime, timedelta
from typing import Dict, List, Optional

# Config
DISCORD_WEBHOOK = os.environ.get("DISCORD_WEBHOOK_URL", "")
PRICE_HISTORY_FILE = os.path.join(os.path.dirname(__file__), "price_history.json")

# Watchlist: 15 high-value MTG cards
WATCHLIST = [
    # Commander Staples
    "Rhystic Study",
    "Smothering Tithe",
    "Esper Sentinel",
    "Dockside Extortionist",
    "Ragavan, Nimble Pilferer",
    # Standard/Modern Chase Cards
    "Sheoldred, the Apocalypse",
    "Atraxa, Grand Unifier",
    "Cavern of Souls",
    "The One Ring",
    "Orcish Bowmasters",
    # Reserved List Classics
    "Gaea's Cradle",
    "Mox Diamond",
    "Wheel of Fortune",
    "Underground Sea",
    "Tropical Island"
]


def load_price_history() -> dict:
    """Load historical price data."""
    if os.path.exists(PRICE_HISTORY_FILE):
        with open(PRICE_HISTORY_FILE, 'r') as f:
            return json.load(f)
    return {}


def save_price_history(data: dict):
    """Save price history to file."""
    # Prune old data (>90 days)
    cutoff = (datetime.now() - timedelta(days=90)).strftime("%Y-%m-%d")
    for card in data:
        data[card] = {k: v for k, v in data[card].items() if k >= cutoff}
    
    with open(PRICE_HISTORY_FILE, 'w') as f:
        json.dump(data, f, indent=2)


def fetch_card_price(card_name: str) -> Optional[dict]:
    """Fetch card data from Scryfall API."""
    url = f"https://api.scryfall.com/cards/named?exact={requests.utils.quote(card_name)}"
    
    try:
        resp = requests.get(url, timeout=10)
        if resp.status_code == 200:
            data = resp.json()
            return {
                "name": data.get("name"),
                "set_name": data.get("set_name"),
                "usd": float(data.get("prices", {}).get("usd") or 0),
                "eur": float(data.get("prices", {}).get("eur") or 0),
                "scryfall_uri": data.get("scryfall_uri"),
                "tcgplayer_uri": data.get("purchase_uris", {}).get("tcgplayer", ""),
                "cardmarket_uri": data.get("purchase_uris", {}).get("cardmarket", ""),
                "image_uri": data.get("image_uris", {}).get("normal", "")
            }
        elif resp.status_code == 429:  # Rate limit
            time.sleep(0.1)
            return fetch_card_price(card_name)  # Retry once
    except Exception as e:
        print(f"Error fetching {card_name}: {e}", file=sys.stderr)
    
    return None


def calculate_signal(current_price: float, yesterday_price: float) -> tuple:
    """
    Calculate BUY/HOLD/SELL signal.
    Returns (signal_emoji, signal_text, color_hex)
    """
    if yesterday_price == 0:
        return ("🆕", "NEW", 0x3498DB)  # Blue for new tracking
    
    change_pct = ((current_price - yesterday_price) / yesterday_price) * 100
    
    if change_pct <= -5.0:
        return ("🟢", "BUY", 0x2ECC71)  # Green
    elif change_pct >= 10.0:
        return ("🔴", "SELL", 0xE74C3C)  # Red
    else:
        return ("🟡", "HOLD", 0xF39C12)  # Yellow


def format_price_change(current: float, previous: float) -> str:
    """Format price change with arrow and percentage."""
    if previous == 0:
        return "NEW"
    
    change_pct = ((current - previous) / previous) * 100
    arrow = "↑" if change_pct >= 0 else "↓"
    return f"{arrow}{abs(change_pct):.1f}%"


def send_discord_report(cards_data: list):
    """Send market report to Discord."""
    if not DISCORD_WEBHOOK:
        print("No Discord webhook configured", file=sys.stderr)
        return
    
    # Group by signal
    buy_cards = [c for c in cards_data if c["signal_text"] == "BUY"]
    hold_cards = [c for c in cards_data if c["signal_text"] == "HOLD"]
    sell_cards = [c for c in cards_data if c["signal_text"] == "SELL"]
    new_cards = [c for c in cards_data if c["signal_text"] == "NEW"]
    
    # Build embed description
    description = ""
    
    if buy_cards:
        description += "**🟢 BUY Signals:**\n"
        for card in buy_cards:
            description += f"• **{card['name']}** — ${card['usd']:.2f} ({card['change']}) | "
            description += f"[TCGPlayer]({card['tcgplayer_uri']}) | [Scryfall]({card['scryfall_uri']})\n"
        description += "\n"
    
    if sell_cards:
        description += "**🔴 SELL Signals:**\n"
        for card in sell_cards:
            description += f"• **{card['name']}** — ${card['usd']:.2f} ({card['change']}) | "
            description += f"[TCGPlayer]({card['tcgplayer_uri']}) | [Scryfall]({card['scryfall_uri']})\n"
        description += "\n"
    
    if hold_cards:
        description += "**🟡 HOLD:**\n"
        for card in hold_cards[:5]:  # Limit to 5 to save space
            description += f"• **{card['name']}** — ${card['usd']:.2f} ({card['change']})\n"
        if len(hold_cards) > 5:
            description += f"_...and {len(hold_cards) - 5} more_\n"
        description += "\n"
    
    if new_cards:
        description += "**🆕 New Tracking:**\n"
        for card in new_cards:
            description += f"• **{card['name']}** — ${card['usd']:.2f}\n"
    
    # Determine overall embed color (priority: BUY > SELL > HOLD)
    if buy_cards:
        color = 0x2ECC71  # Green
    elif sell_cards:
        color = 0xE74C3C  # Red
    else:
        color = 0xF39C12  # Yellow
    
    embed = {
        "embeds": [{
            "title": "📊 MTG Daily Market Report",
            "description": description.strip(),
            "color": color,
            "footer": {
                "text": f"Scryfall API • {datetime.now().strftime('%b %d, %Y')}"
            },
            "timestamp": datetime.utcnow().isoformat()
        }]
    }
    
    try:
        resp = requests.post(DISCORD_WEBHOOK, json=embed, timeout=10)
        if resp.status_code == 204:
            print(f"✅ Report sent to Discord ({len(cards_data)} cards)")
        else:
            print(f"❌ Discord error: {resp.status_code}", file=sys.stderr)
    except Exception as e:
        print(f"❌ Error sending to Discord: {e}", file=sys.stderr)


def main():
    """Main execution."""
    print(f"🃏 MTG Market Monitor — {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Load history
    history = load_price_history()
    today = datetime.now().strftime("%Y-%m-%d")
    yesterday = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
    
    cards_data = []
    
    # Fetch current prices
    for card_name in WATCHLIST:
        print(f"Fetching {card_name}...", end=" ")
        
        card_info = fetch_card_price(card_name)
        if not card_info or card_info["usd"] == 0:
            print("❌ No price data")
            continue
        
        # Get yesterday's price
        yesterday_price = 0
        if card_name in history and yesterday in history[card_name]:
            yesterday_price = history[card_name][yesterday].get("usd", 0)
        
        # Calculate signal
        signal_emoji, signal_text, signal_color = calculate_signal(
            card_info["usd"], yesterday_price
        )
        
        # Store today's price
        if card_name not in history:
            history[card_name] = {}
        history[card_name][today] = {
            "usd": card_info["usd"],
            "eur": card_info["eur"]
        }
        
        # Build card data
        cards_data.append({
            "name": card_info["name"],
            "usd": card_info["usd"],
            "eur": card_info["eur"],
            "change": format_price_change(card_info["usd"], yesterday_price),
            "signal_emoji": signal_emoji,
            "signal_text": signal_text,
            "signal_color": signal_color,
            "scryfall_uri": card_info["scryfall_uri"],
            "tcgplayer_uri": card_info["tcgplayer_uri"],
            "cardmarket_uri": card_info["cardmarket_uri"]
        })
        
        print(f"✅ ${card_info['usd']:.2f} ({signal_emoji} {signal_text})")
        
        # Rate limit respect (Scryfall allows ~10 req/sec)
        time.sleep(0.1)
    
    # Save updated history
    save_price_history(history)
    
    # Send report
    if cards_data:
        send_discord_report(cards_data)
    else:
        print("⚠️ No data to report")
    
    print(f"✅ Complete — {len(cards_data)} cards tracked")


if __name__ == "__main__":
    main()
