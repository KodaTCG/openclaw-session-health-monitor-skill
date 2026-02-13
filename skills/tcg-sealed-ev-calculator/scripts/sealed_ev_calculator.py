#!/usr/bin/env python3
"""
TCG Sealed Product EV Calculator
- Calculates Expected Value of booster boxes
- Supports MTG (Scryfall) and Pokémon (Brave/eBay)
- Sends Discord reports with BUY/HOLD/SELL signals
"""

import os
import sys
import json
import time
import requests
import argparse
from datetime import datetime, timedelta
from typing import Dict, List, Optional

# Config
DISCORD_WEBHOOK = os.environ.get("DISCORD_WEBHOOK_URL", "")
BRAVE_API_KEY = os.environ.get("BRAVE_API_KEY", "")
EV_CACHE_FILE = os.path.join(os.path.dirname(__file__), "ev_cache.json")

# Pull rate constants
MTG_PACKS_PER_BOX = 36
MTG_RARE_RATE = 6.4 / 7.4  # ~86% chance of rare
MTG_MYTHIC_RATE = 1 / 7.4   # ~13% chance of mythic
MTG_UNCOMMON_PER_PACK = 3

POKEMON_PACKS_PER_BOX = 36
POKEMON_RARE_RATE = 0.70
POKEMON_HOLO_RATE = 0.20
POKEMON_ULTRA_RATE = 0.05
POKEMON_SECRET_RATE = 0.03


def load_cache() -> dict:
    """Load cached EV results."""
    if os.path.exists(EV_CACHE_FILE):
        with open(EV_CACHE_FILE, 'r') as f:
            cache = json.load(f)
        # Purge entries >7 days old
        cutoff = (datetime.now() - timedelta(days=7)).isoformat()
        return {k: v for k, v in cache.items() if v.get("timestamp", "") > cutoff}
    return {}


def save_cache(cache: dict):
    """Save EV cache."""
    with open(EV_CACHE_FILE, 'w') as f:
        json.dump(cache, f, indent=2)


def fetch_mtg_set_cards(set_code: str) -> List[dict]:
    """Fetch all cards from an MTG set via Scryfall."""
    url = f"https://api.scryfall.com/cards/search?q=set:{set_code}+is:booster"
    cards = []
    
    while url:
        try:
            resp = requests.get(url, timeout=15)
            if resp.status_code != 200:
                break
            
            data = resp.json()
            for card in data.get("data", []):
                price = float(card.get("prices", {}).get("usd") or 0)
                if price >= 1.0:  # Only count cards worth >=$1
                    cards.append({
                        "name": card.get("name"),
                        "rarity": card.get("rarity"),
                        "price": price,
                        "set_name": card.get("set_name"),
                        "scryfall_uri": card.get("scryfall_uri")
                    })
            
            url = data.get("next_page")
            if url:
                time.sleep(0.1)  # Rate limit respect
        except Exception as e:
            print(f"Error fetching MTG set: {e}", file=sys.stderr)
            break
    
    return cards


def calculate_mtg_ev(set_code: str, box_price: float) -> Optional[dict]:
    """Calculate EV for an MTG booster box."""
    print(f"Fetching MTG set: {set_code}...")
    cards = fetch_mtg_set_cards(set_code)
    
    if not cards:
        print("❌ No cards found")
        return None
    
    # Group by rarity
    rares = [c for c in cards if c["rarity"] == "rare"]
    mythics = [c for c in cards if c["rarity"] == "mythic"]
    uncommons = [c for c in cards if c["rarity"] == "uncommon"]
    
    # Calculate EV per pack
    rare_ev = sum(c["price"] for c in rares) / len(rares) * MTG_RARE_RATE if rares else 0
    mythic_ev = sum(c["price"] for c in mythics) / len(mythics) * MTG_MYTHIC_RATE if mythics else 0
    uncommon_ev = sum(c["price"] for c in uncommons) / len(uncommons) * MTG_UNCOMMON_PER_PACK if uncommons else 0
    
    pack_ev = rare_ev + mythic_ev + uncommon_ev
    box_ev = pack_ev * MTG_PACKS_PER_BOX
    
    # Top chase cards
    chase_cards = sorted(cards, key=lambda x: x["price"], reverse=True)[:5]
    
    # Calculate pull rates for chase cards
    for card in chase_cards:
        if card["rarity"] == "mythic":
            card["pull_rate"] = (1 / len(mythics)) * MTG_MYTHIC_RATE * MTG_PACKS_PER_BOX
        elif card["rarity"] == "rare":
            card["pull_rate"] = (1 / len(rares)) * MTG_RARE_RATE * MTG_PACKS_PER_BOX
        else:
            card["pull_rate"] = (MTG_UNCOMMON_PER_PACK / len(uncommons)) * MTG_PACKS_PER_BOX
    
    return {
        "set_name": cards[0]["set_name"] if cards else set_code,
        "box_ev": round(box_ev, 2),
        "box_price": box_price,
        "ev_ratio": round((box_ev / box_price) * 100, 1) if box_price > 0 else 0,
        "chase_cards": chase_cards,
        "total_cards": len(cards),
        "game": "mtg"
    }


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


def calculate_pokemon_ev(set_name: str, box_price: float) -> Optional[dict]:
    """
    Calculate EV for a Pokémon booster box.
    NOTE: This is simplified - real implementation would scrape prices.
    """
    print(f"⚠️ Pokémon EV calculation requires manual price data (not yet implemented)")
    print(f"Set: {set_name}, Box Price: ${box_price}")
    
    # Placeholder - would need to:
    # 1. Search for set checklist
    # 2. Scrape eBay prices for each card
    # 3. Apply pull rates
    # 4. Calculate EV
    
    return {
        "set_name": set_name,
        "box_ev": 0,
        "box_price": box_price,
        "ev_ratio": 0,
        "chase_cards": [],
        "total_cards": 0,
        "game": "pokemon",
        "note": "Pokémon EV calculation requires manual implementation (eBay scraping)"
    }


def send_discord_report(ev_data: dict):
    """Send EV report to Discord."""
    if not DISCORD_WEBHOOK:
        print("No Discord webhook configured", file=sys.stderr)
        return
    
    # Determine verdict
    ev_ratio = ev_data["ev_ratio"]
    if ev_ratio >= 110:
        verdict = f"🟢 WORTH OPENING (+${ev_data['box_ev'] - ev_data['box_price']:.2f} profit)"
        color = 0x2ECC71
    elif ev_ratio >= 90:
        verdict = f"🟡 MARGINAL ({ev_ratio}% EV)"
        color = 0xF39C12
    else:
        verdict = f"🔴 SELL SEALED (${ev_data['box_price'] - ev_data['box_ev']:.2f} loss if opened)"
        color = 0xE74C3C
    
    # Build description
    description = f"**💰 Expected Value:** ${ev_data['box_ev']:.2f}\n"
    description += f"**📦 Box Price:** ${ev_data['box_price']:.2f}\n"
    description += f"**📊 EV Ratio:** {ev_ratio}%\n\n"
    description += f"**{verdict}**\n\n"
    
    if ev_data["chase_cards"]:
        description += "**Top Chase Cards:**\n"
        for card in ev_data["chase_cards"][:5]:
            pull_pct = card.get("pull_rate", 0) * 100
            description += f"• **{card['name']}** — ${card['price']:.2f}"
            if pull_pct > 0:
                description += f" ({pull_pct:.1f}% pull chance per box)"
            description += "\n"
        description += "\n"
    
    description += "⚠️ _Note: EV assumes selling singles at market price. Bulk/fees not included._"
    
    embed = {
        "embeds": [{
            "title": f"📦 {ev_data['set_name']} Booster Box EV",
            "description": description,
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
            print(f"✅ Report sent to Discord")
        else:
            print(f"❌ Discord error: {resp.status_code}", file=sys.stderr)
    except Exception as e:
        print(f"❌ Error sending to Discord: {e}", file=sys.stderr)


def main():
    """Main execution."""
    parser = argparse.ArgumentParser(description="TCG Sealed EV Calculator")
    parser.add_argument("--game", choices=["mtg", "pokemon"], help="Game type")
    parser.add_argument("--set", help="Set name or code")
    parser.add_argument("--box-price", type=float, help="Current box price in USD")
    parser.add_argument("--auto", action="store_true", help="Auto mode (check latest sets)")
    args = parser.parse_args()
    
    print(f"📦 TCG Sealed EV Calculator — {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    if args.auto:
        # Auto mode: Check latest MTG set
        print("🔄 Auto mode: Checking latest MTG sets...")
        # Latest sets (hardcoded for now - would query Scryfall in production)
        recent_sets = [
            ("mkm", "Murders at Karlov Manor", 115),  # Example
            ("otj", "Outlaws of Thunder Junction", 120)
        ]
        
        for set_code, set_name, box_price in recent_sets[:1]:  # Just check 1 for now
            ev_data = calculate_mtg_ev(set_code, box_price)
            if ev_data:
                send_discord_report(ev_data)
                time.sleep(2)
    
    elif args.game and args.set and args.box_price:
        # Manual mode
        if args.game == "mtg":
            ev_data = calculate_mtg_ev(args.set, args.box_price)
        else:
            ev_data = calculate_pokemon_ev(args.set, args.box_price)
        
        if ev_data:
            send_discord_report(ev_data)
    
    else:
        parser.print_help()
        sys.exit(1)
    
    print("✅ Complete")


if __name__ == "__main__":
    main()
