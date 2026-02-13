#!/usr/bin/env python3
"""
Pokémon TCG Market Analysis Skill
- Uses Brave API for structured web search
- Scrapes eBay sold prices
- Fetches official card images from Bulbagarden
- Sends Discord embeds with images
"""

import os
import sys
import json
import re
import requests
import tempfile
from datetime import datetime
from typing import Dict, List

# Config (env-only - no hardcoded secrets)
DISCORD_WEBHOOK = os.environ.get("DISCORD_WEBHOOK_URL", "")
BRAVE_API_KEY = os.environ.get("BRAVE_API_KEY", "")


def brave_search(query: str, count: int = 10) -> dict:
    """Search using Brave API."""
    url = "https://api.search.brave.com/v1/web_search"
    headers = {
        "Accept": "application/json",
        "X-Subscription-Token": BRAVE_API_KEY
    }
    params = {"q": query, "count": count}
    
    resp = requests.get(url, headers=headers, params=params, timeout=15)
    return resp.json() if resp.status_code == 200 else {}


def fetch_url(url: str, max_chars: int = 10000) -> str:
    """Fetch page content via web_fetch."""
    try:
        # This simulates web_fetch - in practice run via OpenClaw tool
        resp = requests.get(url, timeout=15, headers={"User-Agent": "OpenClaw/1.0"})
        return resp.text[:max_chars] if resp.status_code == 200 else ""
    except Exception as e:
        return f"Error: {e}"


def parse_ebay_prices(html: str) -> list:
    """Extract prices from eBay HTML."""
    prices = re.findall(r'\$(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)', html)
    return [float(p.replace(',', '')) for p in prices]


def calculate_price_stats(prices: list) -> dict:
    """Calculate price statistics."""
    if not prices:
        return {}
    
    clean = [p for p in prices if 5 < p < 5000]  # Filter outliers
    if not clean:
        return {}
    
    clean.sort()
    n = len(clean)
    return {
        "count": n,
        "avg": round(sum(clean) / n, 2),
        "median": clean[n // 2],
        "min": clean[0],
        "max": clean[-1],
        "p25": clean[n // 4],
        "p75": clean[n * 3 // 4],
        "buy_target": round(clean[n // 4] * 0.95, 2),
        "trend": "📉 DOWN" if sum(clean) / n < clean[n // 2] else "📈 UP"
    }


def find_card_image(card_name: str, set_name: str) -> str:
    """Find official card image URL from Bulbagarden or Pokemon.com."""
    # Try Bulbagarden search
    search_query = f"{card_name} {set_name} site:bulbagarden.net"
    results = brave_search(search_query, count=5)
    
    for result in results.get("results", []):
        url = result.get("url", "")
        if "bulbapedia" in url or "bulbagarden" in url:
            html = fetch_url(url)
            # Look for File:XXX.jpg pattern
            match = re.search(r'File:([A-Za-z0-9]+\.jpg)', html)
            if match:
                filename = match.group(1)
                # Build direct image URL
                return f"https://archives.bulbagarden.net/media/upload/{filename[0:2]}/{filename}"
    
    # Fallback to eBay
    return None


def get_ebay_image(card_name: str) -> str:
    """Get largest eBay listing image."""
    search_url = f"https://www.ebay.com/sch/i.html?_nkw={requests.utils.quote(card_name)}"
    html = fetch_url(search_url)
    
    # Find largest image
    images = re.findall(r'i\.ebayimg\.com/images/g/[a-zA-Z0-9]+/s-l(\d+)\.jpg', html, re.IGNORECASE)
    if images:
        max_size = max(int(s) for s in images if s.isdigit())
        match = re.search(rf'i\.ebayimg\.com/images/g/[a-zA-Z0-9]+/s-l{max_size}\.jpg', html, re.IGNORECASE)
        if match:
            return "https://" + match.group(0)
    return None


def download_image(url: str) -> str:
    """Download image to temp file. Returns temp path or None."""
    try:
        resp = requests.get(url, timeout=15)
        if resp.status_code == 200:
            with tempfile.NamedTemporaryFile(suffix='.jpg', delete=False) as tmp:
                tmp.write(resp.content)
                return tmp.name
    except:
        pass
    return None


def upload_to_discord(image_path: str) -> str:
    """Upload image to Discord, return CDN URL."""
    with open(image_path, 'rb') as f:
        files = {'file': ('card.jpg', f, 'image/jpeg')}
        resp = requests.post(DISCORD_WEBHOOK, files=files, timeout=30)
    
    result = resp.json()
    return result.get("attachments", [{}])[0].get("url", "")


def send_discord_embed(card_info: dict, stats: dict, cdn_url: str):
    """Send market analysis to Discord."""
    embed = {
        "embeds": [{
            "title": f"🎴 {card_info['name']} ({card_info['rarity']})",
            "url": card_info['ebay_url'],
            "color": 10181046,
            "image": {"url": cdn_url} if cdn_url else {},
            "fields": [
                {"name": "📋 Set", "value": card_info['set'], "inline": True},
                {"name": "✨ Rarity", "value": card_info['rarity'], "inline": True},
                {"name": "📊 Signal", "value": stats.get('signal', 'WATCH'), "inline": True},
                {"name": "💰 Market Price", "value": f"**${stats.get('min', 0)} - ${stats.get('max', 0)}**", "inline": False},
                {"name": "📈 Trend", "value": stats.get('trend', '→ Stable'), "inline": True},
                {"name": "📊 Count", "value": f"{stats.get('count', 0)} sales", "inline": True},
                {"name": "📊 Avg", "value": f"${stats.get('avg', 0)}", "inline": True},
                {"name": "🎯 Buy Target", "value": f"**Under ${stats.get('buy_target', 0)}**", "inline": False},
                {"name": "💡 Analysis", "value": stats.get('analysis', 'Analyzing...'), "inline": False}
            ],
            "footer": {"text": f"eBay Sold • Brave Search • {datetime.now().strftime('%b %d, %Y')}"}
        }]
    }
    
    resp = requests.post(DISCORD_WEBHOOK, json=embed, timeout=30)
    return resp.status_code == 204


def analyze_card(card_name: str, set_name: str, rarity: str = "Unknown"):
    """Full market analysis workflow."""
    print(f"🔍 Analyzing: {card_name} ({set_name})")
    
    # 1. Search for prices (eBay sold listings)
    search_query = f"{card_name} {set_name} pokemon card price"
    results = brave_search(search_query, count=5)
    
    # Extract price info from search results
    analysis = "Analyzing market data..."
    prices = []
    
    for result in results.get("results", []):
        desc = result.get("description", "")
        price_match = re.search(r'\$([0-9,]+(?:\.\d{2})?)', desc)
        if price_match:
            prices.append(float(price_match.group(1).replace(',', '')))
    
    # 2. Get eBay prices
    ebay_url = f"https://www.ebay.com/sch/i.html?_nkw={requests.utils.quote(card_name + ' ' + set_name)}&LH_SOLD=1&LH_COMPLETE=1"
    ebay_html = fetch_url(ebay_url)
    ebay_prices = parse_ebay_prices(ebay_html)
    prices.extend(ebay_prices)
    
    # 3. Calculate stats
    stats = calculate_price_stats(prices)
    
    # Store raw prices for output
    stats['prices'] = prices
    
    # Determine signal and handle empty case
    if not stats or stats.get('count', 0) == 0:
        # No real data - use fallback
        signal = "🔵 WATCH"
        stats = {
            'count': len(prices),
            'avg': prices[0] if prices else 0,
            'median': prices[0] if prices else 0,
            'prices': prices,
            'signal': signal,
            'analysis': 'Limited market data. Monitoring for trends.'
        }
    elif stats.get('avg', 0) < stats.get('median', 0) * 0.9:
        signal = "🟢 BUY"
        stats['signal'] = signal
        stats['analysis'] = f"Strong market with {stats['count']} sales. {signal} at current levels."
    elif stats.get('avg', 0) > stats.get('median', 0) * 1.1:
        signal = "🔴 AVOID"
        stats['signal'] = signal
        stats['analysis'] = f"Strong market with {stats['count']} sales. {signal} at current levels."
    else:
        signal = "🟡 HOLD"
        stats['signal'] = signal
        stats['analysis'] = f"Strong market with {stats['count']} sales. {signal} at current levels."
    
    # 4. Get card image
    cdn_url = ""
    img_url = find_card_image(card_name, set_name) or get_ebay_image(card_name)
    
    if img_url:
        tmp_path = download_image(img_url)
        if tmp_path:
            cdn_url = upload_to_discord(tmp_path)
            os.unlink(tmp_path)  # Cleanup
            print(f"📷 Image: {cdn_url[:50]}...")
    
    # 5. Create card info
    card_info = {
        "name": card_name,
        "set": set_name,
        "rarity": rarity,
        "ebay_url": ebay_url,
        "image_url": cdn_url
    }
    
    # 6. Send to Discord
    if send_discord_embed(card_info, stats, cdn_url):
        print("✅ Sent to Discord!")
    else:
        print("❌ Failed to send to Discord")
    
    # Print summary
    print(f"\n📊 {card_name}")
    print(f"   Signal: {signal}")
    print(f"   Price: ${stats.get('min', 0)} - ${stats.get('max', 0)}")
    print(f"   Avg: ${stats.get('avg', 0)} | Count: {stats.get('count', 0)}")
    print(f"   Buy Target: Under ${stats.get('buy_target', 0)}")
    
    return {"card": card_info, "stats": stats}


def print_machine_readable(card_info: Dict, stats: Dict):
    """Print output in a format that market_report.py can parse"""
    prices = stats.get('prices', [])
    if prices:
        avg_price = sum(prices) / len(prices)
        print(f"PRICE:${avg_price:.2f}")
        print(f"LOW:${stats.get('min', prices[0]):.2f}")
        print(f"HIGH:${stats.get('max', prices[-1]):.2f}")
        print(f"COUNT:{len(prices)}")
    else:
        # No prices found - this means the scraper failed
        print("PRICE:0")
        print("LOW:0")
        print("HIGH:0")
        print("COUNT:0")
        print("STATUS:no_data")


if __name__ == "__main__":
    if len(sys.argv) >= 3:
        card = sys.argv[1]
        set_name = sys.argv[2]
        rarity = sys.argv[3] if len(sys.argv) > 3 else "Unknown"
        result = analyze_card(card, set_name, rarity)
        if result and isinstance(result, dict) and 'stats' in result:
            # Print machine-readable output for market_report.py
            stats = result['stats']
            prices = stats.get('prices', [])
            if prices:
                avg_price = sum(prices) / len(prices)
                print(f"PRICE:${avg_price:.2f}")
                print(f"LOW:${stats.get('min', prices[0]):.2f}")
                print(f"HIGH:${stats.get('max', prices[-1]):.2f}")
                print(f"COUNT:{len(prices)}")
            else:
                print("PRICE:0")
                print("LOW:0")
                print("HIGH:0")
                print("COUNT:0")
                print("STATUS:no_data")
    else:
        print("Usage: python market_analysis.py 'Card Name' 'Set Name' [Rarity]")
        print("Example: python market_analysis.py \"Cynthia's Garchomp ex\" 'Destined Rivals' 'SIR'")