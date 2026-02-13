#!/usr/bin/env python3
"""Pokemon TCG Market Analytics - Single Webhook Edition"""

import os
import sys
sys.path.insert(0, os.path.dirname(__file__))

import requests
from datetime import datetime, timezone
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass

DISCORD_WEBHOOK = os.environ.get("DISCORD_WEBHOOK_URL", "")
BRAVE_API_KEY = os.environ.get("BRAVE_API_KEY", "")
TCGDEX_BASE = "https://api.tcgdex.net/v2/en"

# Series slug mapping for URL building
SERIES_SLUGS = {
    "sv": "sv-scarlet-violet",
    "swsh": "swsh-sword-shield",
    "sm": "sm-sun-moon",
    "xy": "xy-xy",
    "bw": "bw-black-white",
    "hgss": "hgss-heartgold-soulsilver",
    "dp": "dp-diamond-pearl",
    "ex": "ex-ex",
    "e": "e-e-card",
    "neo": "neo-neo",
    "gym": "gym-gym",
    "base": "base-base",
}

def slugify(text: str) -> str:
    """Convert text to URL-friendly slug."""
    text = text.lower()
    text = text.replace("'", "")
    text = text.replace(" & ", "-")
    text = text.replace(" ", "-")
    text = text.replace("♀", "f")
    text = text.replace("♂", "m")
    return text

def build_tcgdex_url(local_id: str, card_name: str, set_id: str, set_name: str) -> str:
    """Build proper TCGdex website URL."""
    # Parse series from set_id (e.g., "sv10" -> "sv")
    series = "".join([c for c in set_id if c.isalpha()])
    series_slug = SERIES_SLUGS.get(series, f"{series}-{series}")
    
    set_slug = slugify(set_name)
    card_slug = slugify(card_name)
    
    return f"https://tcgdex.net/database/{series_slug}/{set_id}-{set_slug}/{local_id}-{card_slug}"

@dataclass
class CardData:
    name: str
    set_name: str
    set_id: str
    local_id: str
    rarity: str
    image_url: str
    price_usd: Optional[float] = None
    price_eur: Optional[float] = None
    trend_7d: Optional[float] = None
    trend_30d: Optional[float] = None
    
    @property
    def tcgdex_url(self) -> str:
        """Get proper TCGdex website URL."""
        return build_tcgdex_url(self.local_id, self.name, self.set_id, self.set_name)

@dataclass  
class Signal:
    type: str
    emoji: str
    color: int
    score: int

SIGNALS = {
    "BUY": {"emoji": "🟢", "color": 0x22C55E},
    "SELL": {"emoji": "🔴", "color": 0xEF4444},
    "HOLD": {"emoji": "🔵", "color": 0x3B82F6},
    "RISING_STAR": {"emoji": "⭐", "color": 0xF59E0B},
    "FALLING_KNIFE": {"emoji": "🔪", "color": 0x8B5CF6},
}

def tcgdex_find_cards(name: str, set_filter: Optional[str] = None, limit: int = 10) -> List[Dict]:
    try:
        url = f"{TCGDEX_BASE}/cards"
        params = {"name": name}
        resp = requests.get(url, params=params, timeout=15)
        if resp.status_code == 200:
            results = resp.json()
            if results:
                if set_filter:
                    filtered = [r for r in results if set_filter.lower() in r.get("set", {}).get("name", "").lower()]
                    if filtered:
                        return filtered[:limit]
                return results[:limit]
        
        if set_filter:
            sets_resp = requests.get(f"{TCGDEX_BASE}/sets", timeout=15)
            if sets_resp.status_code == 200:
                set_id = None
                for s in sets_resp.json():
                    if set_filter.lower() in s.get("name", "").lower():
                        set_id = s.get("id")
                        break
                
                if set_id:
                    set_resp = requests.get(f"{TCGDEX_BASE}/sets/{set_id}", timeout=15)
                    if set_resp.status_code == 200:
                        cards = set_resp.json().get("cards", [])
                        matches = [c for c in cards if name.lower() in c.get("name", "").lower()]
                        return matches[:limit]
    except:
        pass
    return []

def tcgdex_get_card(card_id: str) -> Optional[Dict]:
    try:
        resp = requests.get(f"{TCGDEX_BASE}/cards/{card_id}", timeout=10)
        if resp.status_code == 200:
            return resp.json()
    except:
        pass
    return None

def parse_card_data(card: Dict) -> CardData:
    pricing = card.get("pricing", {})
    tcg = pricing.get("tcgplayer", {}) or {}
    cm = pricing.get("cardmarket", {}) or {}
    set_info = card.get("set", {})
    
    price_usd = None
    for variant in ["holofoil", "reverse-holofoil", "normal"]:
        if variant in tcg:
            price_usd = tcg[variant].get("marketPrice") or tcg[variant].get("midPrice")
            if price_usd:
                break
    
    price_eur = cm.get("avg") or cm.get("trend")
    
    trend_7d = None
    trend_30d = None
    if price_eur and cm.get("avg7"):
        trend_7d = ((price_eur - cm["avg7"]) / cm["avg7"]) * 100
    if price_eur and cm.get("avg30"):
        trend_30d = ((price_eur - cm["avg30"]) / cm["avg30"]) * 100
    
    return CardData(
        name=card.get("name", "Unknown"),
        set_name=set_info.get("name", "Unknown"),
        set_id=set_info.get("id", ""),
        local_id=card.get("localId", ""),
        rarity=card.get("rarity", "Unknown"),
        image_url=card.get("image", ""),
        price_usd=price_usd,
        price_eur=price_eur,
        trend_7d=trend_7d,
        trend_30d=trend_30d
    )

def calculate_signal(card: CardData) -> Signal:
    score = 0
    
    if card.price_usd:
        if card.price_usd < 30:
            score += 1
        elif card.price_usd > 150:
            score -= 1
    
    if card.trend_7d is not None:
        if card.trend_7d > 15:
            score += 3
        elif card.trend_7d > 5:
            score += 1
        elif card.trend_7d < -15:
            score -= 3
    
    if card.trend_30d is not None:
        if card.trend_30d > 20:
            score += 2
        elif card.trend_30d < -20:
            score -= 2
    
    if score >= 4:
        stype = "BUY"
    elif score >= 2:
        stype = "RISING_STAR"
    elif score <= -4:
        stype = "SELL"
    elif score <= -2:
        stype = "FALLING_KNIFE"
    else:
        stype = "HOLD"
    
    info = SIGNALS[stype]
    return Signal(type=stype, emoji=info["emoji"], color=info["color"], score=score)

def analyze_card(name: str, set_name: Optional[str] = None) -> Optional[Tuple[CardData, Signal]]:
    print(f"🔍 {name}", end=" ")
    
    matches = tcgdex_find_cards(name, set_name, limit=10)
    if not matches:
        print("❌")
        return None
    
    cards_with_data = []
    for ref in matches:
        card_data = tcgdex_get_card(ref.get("id"))
        if card_data:
            cards_with_data.append(parse_card_data(card_data))
    
    if not cards_with_data:
        print("❌")
        return None
    
    cards_with_data.sort(key=lambda c: c.price_usd or c.price_eur or 0, reverse=True)
    card = cards_with_data[0]
    signal = calculate_signal(card)
    
    price_str = f"${card.price_usd:.0f}" if card.price_usd else (f"€{card.price_eur:.0f}" if card.price_eur else "N/A")
    print(f"→ {price_str} {signal.emoji}")
    
    return card, signal

WATCHLIST = [
    ("Cynthia's Garchomp ex", "Destined Rivals"),
    ("Team Rocket's Mewtwo ex", "Destined Rivals"),
    ("Charizard VMAX", ""),
    ("Miraidon ex", ""),
    ("Iron Valiant ex", ""),
    ("Pikachu ex", ""),
    ("Mew ex", ""),
]

def daily_report():
    print("\n📊 Daily Market Report")
    print("=" * 40)
    
    results = []
    for name, set_name in WATCHLIST:
        result = analyze_card(name, set_name)
        if result:
            results.append(result)
    
    if not results:
        print("❌ No cards")
        return
    
    sorted_results = sorted(results, key=lambda x: x[1].score, reverse=True)
    
    lines = ["**Market Report** · " + datetime.now().strftime("%b %d, %Y"), ""]
    
    # Top picks section
    buys = [(c, s) for c, s in sorted_results if s.type in ["BUY", "RISING_STAR"]]
    if buys:
        lines.append("🎯 **Top Picks**")
        for card, signal in buys[:3]:
            price = f"${card.price_usd:.0f}" if card.price_usd else f"€{card.price_eur:.0f}"
            trend = f" ({card.trend_7d:+.0f}%)" if card.trend_7d else ""
            card_link = f"[{card.name}]({card.tcgdex_url})"
            lines.append(f"{signal.emoji} **{card_link}** · {price}{trend}")
        lines.append("")
    
    # All cards table
    lines.append("**All Signals:**")
    for card, signal in sorted_results:
        price = f"${card.price_usd:.0f}" if card.price_usd else (f"€{card.price_eur:.0f}" if card.price_eur else "N/A")
        trend = ""
        if card.trend_7d is not None:
            trend = f" ({card.trend_7d:+.0f}%)"
        set_short = card.set_name[:25] + "..." if len(card.set_name) > 25 else card.set_name
        card_link = f"[{card.name}]({card.tcgdex_url})"
        lines.append(f"{signal.emoji} {card_link} · **{price}**{trend} · {signal.type}")
        lines.append(f"   └ {set_short}")
    
    lines.append("")
    lines.append(f"📊 {len(results)} cards analyzed · Data: TCGdex")
    
    # Find best card for thumbnail
    thumb_card = None
    for card, sig in sorted_results:
        if sig.type in ["BUY", "RISING_STAR"] and card.image_url:
            thumb_card = card
            break
    if not thumb_card:
        thumb_card = sorted_results[0][0]
    
    embed = {
        "title": "📈 Pokemon TCG Market Analytics",
        "description": "\n".join(lines),
        "color": 0x3B82F6,
        "footer": {"text": "Live data from TCGdex"},
        "timestamp": datetime.now(timezone.utc).isoformat()
    }
    
    if thumb_card and thumb_card.image_url:
        embed["thumbnail"] = {"url": thumb_card.image_url + "/high.png"}
    
    if DISCORD_WEBHOOK:
        try:
            resp = requests.post(DISCORD_WEBHOOK, json={"embeds": [embed]}, timeout=30)
            if resp.status_code in [200, 204]:
                print(f"\n✅ Sent to Discord ({len(results)} cards in ONE message)")
            else:
                print(f"\n❌ Discord error: {resp.status_code}")
        except Exception as e:
            print(f"\n❌ Error: {e}")
    else:
        print("\n⚠️ No Discord webhook configured")

if __name__ == "__main__":
    daily_report()
