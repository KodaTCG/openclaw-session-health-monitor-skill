#!/usr/bin/env python3
"""
TCG Grading ROI Calculator
Analyzes whether grading a card is profitable using PriceCharting + Scryfall data.
"""

import os
import sys
import json
import re
import requests
import time
from datetime import datetime
from typing import Dict, List, Optional, Tuple
from statistics import median, mean

# Config
DISCORD_WEBHOOK = os.environ.get("DISCORD_WEBHOOK_URL", "")
BRAVE_API_KEY = os.environ.get("BRAVE_API_KEY", "")

# Grading costs (per card, USD)
GRADING_TIERS = {
    "PSA Economy": {"fee": 20, "days": 65, "shipping": 10},
    "PSA Value": {"fee": 35, "days": 45, "shipping": 10},
    "PSA Regular": {"fee": 75, "days": 20, "shipping": 10},
    "PSA Express": {"fee": 150, "days": 10, "shipping": 10},
    "BGS Standard": {"fee": 25, "days": 50, "shipping": 10},
    "BGS Express": {"fee": 100, "days": 10, "shipping": 10},
    "CGC Standard": {"fee": 20, "days": 50, "shipping": 10},
}

# Grade probability distribution (modern pack-fresh)
GRADE_PROBABILITY = {
    "PSA 10": 0.20,
    "PSA 9": 0.50,
    "PSA 8": 0.30,
}


def brave_search(query: str, count: int = 5) -> dict:
    """Search using Brave API."""
    if not BRAVE_API_KEY:
        return {}
    url = "https://api.search.brave.com/res/v1/web/search"
    headers = {"Accept": "application/json", "X-Subscription-Token": BRAVE_API_KEY}
    params = {"q": query, "count": count}
    try:
        resp = requests.get(url, headers=headers, params=params, timeout=15)
        return resp.json() if resp.status_code == 200 else {}
    except Exception as e:
        print(f"  Brave search error: {e}")
        return {}


def fetch_pricecharting(card_name: str, set_name: str = "") -> Dict[str, Optional[float]]:
    """
    Fetch card prices from PriceCharting via Brave Search + chart_data parsing.
    PriceCharting embeds VGPC.chart_data JSON in HTML with historical prices in CENTS.
    Keys: 'used' = raw/ungraded, 'graded' = PSA 10, 'new' = near mint, 'cib' = complete
    Returns dict with 'raw', 'PSA 8', 'PSA 9', 'PSA 10' prices in dollars.
    """
    prices = {"raw": None, "PSA 8": None, "PSA 9": None, "PSA 10": None}
    
    # Find PriceCharting page via Brave
    search_query = f"site:pricecharting.com pokemon {card_name}"
    if set_name:
        search_query += f" {set_name}"
    
    data = brave_search(search_query, count=5)
    
    pc_url = None
    for result in data.get("web", {}).get("results", []):
        url = result.get("url", "")
        if "pricecharting.com/game/pokemon" in url:
            pc_url = url
            break
    
    if not pc_url:
        print(f"  ⚠️  No PriceCharting page found")
        return prices
    
    print(f"  📊 Found PriceCharting: {pc_url}")
    
    try:
        import subprocess
        result = subprocess.run(
            ["curl", "-sL", "-H", "User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
             "--max-time", "15", pc_url],
            capture_output=True, text=True, timeout=20
        )
        html = result.stdout
        
        # Extract VGPC.chart_data JSON — contains all price history in CENTS
        chart_match = re.search(r'VGPC\.chart_data\s*=\s*(\{[^;]+\});', html)
        
        if chart_match:
            chart_data = json.loads(chart_match.group(1))
            
            # Get latest price from each series (last element, index 1 = price in cents)
            def get_latest_price(series_name):
                series = chart_data.get(series_name, [])
                if series and len(series) > 0:
                    latest = series[-1]  # [timestamp_ms, price_in_cents]
                    if len(latest) >= 2 and latest[1] > 0:
                        return latest[1] / 100.0  # Convert cents to dollars
                return None
            
            # Map PriceCharting keys to our price categories
            # "used" = raw/ungraded sold price
            # "graded" = PSA 10 / gem mint
            # "new" = near mint / sealed
            # "manualonly" = BGS/manual graded (often higher than PSA)
            # "boxonly" = box price (not relevant for singles)
            
            prices["raw"] = get_latest_price("used")
            prices["PSA 10"] = get_latest_price("graded")
            
            # PriceCharting doesn't separate PSA 9 vs 8 in chart_data
            # Estimate from PSA 10: PSA 9 ≈ 60-70% of PSA 10, PSA 8 ≈ 40-50% of PSA 10
            if prices["PSA 10"]:
                prices["PSA 9"] = prices["PSA 10"] * 0.65
                prices["PSA 8"] = prices["PSA 10"] * 0.45
            
            # Log what we found
            for key, val in prices.items():
                if val:
                    print(f"  ✅ {key}: ${val:.2f}")
        else:
            print(f"  ⚠️  No chart_data found in PriceCharting page")
            # Fallback: parse dollar amounts from visible text
            all_prices = re.findall(r'\$(\d{1,6}\.\d{2})', html)
            all_prices = [float(p) for p in all_prices if 0.50 < float(p) < 100000]
            if all_prices:
                prices["raw"] = median(all_prices)
                print(f"  ✅ Raw (from page text): ${prices['raw']:.2f}")
        
    except json.JSONDecodeError as e:
        print(f"  ⚠️  Failed to parse chart_data JSON: {e}")
    except Exception as e:
        print(f"  ⚠️  PriceCharting fetch error: {e}")
    
    return prices


def fetch_ebay_prices_brave(card_name: str, grade: str = "") -> List[float]:
    """Fetch eBay sold prices via Brave Search."""
    query = f"{card_name} {grade} pokemon card sold eBay price 2026"
    data = brave_search(query, count=10)
    
    prices = []
    for result in data.get("web", {}).get("results", []):
        text = result.get("description", "") + " " + result.get("title", "")
        found = re.findall(r'\$(\d{1,6}(?:,\d{3})*(?:\.\d{2})?)', text)
        for p in found:
            val = float(p.replace(',', ''))
            if 1.0 < val < 50000:
                prices.append(val)
    
    return prices


def fetch_scryfall_price(card_name: str) -> Optional[float]:
    """Fetch MTG card price from Scryfall."""
    try:
        url = f"https://api.scryfall.com/cards/named"
        params = {"exact": card_name}
        resp = requests.get(url, params=params, timeout=10)
        if resp.status_code == 200:
            data = resp.json()
            if "prices" in data and data["prices"].get("usd"):
                return float(data["prices"]["usd"])
    except Exception as e:
        print(f"  Scryfall error: {e}")
    return None


def get_card_prices(card_name: str, card_type: str = "pokemon", set_name: str = "") -> Dict:
    """Get raw and graded prices for a card."""
    print(f"\n🔍 Fetching prices for: {card_name}")
    
    prices = {
        "raw": None,
        "PSA 10": None,
        "PSA 9": None,
        "PSA 8": None,
        "card_name": card_name,
        "card_type": card_type,
        "source": "unknown"
    }
    
    if card_type.lower() == "mtg":
        # Use Scryfall for MTG raw price
        scryfall_price = fetch_scryfall_price(card_name)
        if scryfall_price:
            prices["raw"] = scryfall_price
            prices["source"] = "scryfall"
            print(f"  ✅ Scryfall raw price: ${scryfall_price:.2f}")
        
        # Try to get graded prices via Brave
        for grade in ["PSA 10", "PSA 9", "PSA 8"]:
            print(f"  🔎 Searching for {grade}...")
            grade_prices = fetch_ebay_prices_brave(card_name, grade)
            time.sleep(0.5)
            if grade_prices:
                prices[grade] = median(grade_prices)
                print(f"  ✅ {grade}: ${prices[grade]:.2f}")
            else:
                print(f"  ⚠️  No {grade} data found")
    else:
        # Pokemon: Try PriceCharting first (best data source)
        print(f"  📊 Checking PriceCharting...")
        pc_prices = fetch_pricecharting(card_name, set_name)
        time.sleep(1)
        
        for key in ["raw", "PSA 10", "PSA 9", "PSA 8"]:
            if pc_prices.get(key):
                prices[key] = pc_prices[key]
                prices["source"] = "pricecharting"
        
        if prices["raw"]:
            print(f"  ✅ PriceCharting raw: ${prices['raw']:.2f}")
        
        # Fill gaps with Brave Search → eBay data
        if not prices["raw"]:
            print(f"  🔎 Searching Brave for raw price...")
            raw_prices = fetch_ebay_prices_brave(card_name, "raw -psa -bgs -cgc")
            time.sleep(0.5)
            if raw_prices:
                prices["raw"] = median(raw_prices)
                prices["source"] = "brave/ebay"
                print(f"  ✅ Raw price: ${prices['raw']:.2f}")
        
        for grade in ["PSA 10", "PSA 9", "PSA 8"]:
            if not prices[grade]:
                print(f"  🔎 Searching Brave for {grade}...")
                grade_prices = fetch_ebay_prices_brave(card_name, grade)
                time.sleep(0.5)
                if grade_prices:
                    prices[grade] = median(grade_prices)
                    print(f"  ✅ {grade}: ${prices[grade]:.2f}")
        
        # Try PriceCharting summary text for graded prices
        if prices["raw"] and not prices["PSA 10"]:
            print(f"  🔎 Searching for graded price data...")
            pc_data = brave_search(f"pricecharting.com {card_name} pokemon PSA 10 price", count=5)
            time.sleep(0.5)
            for result in pc_data.get("web", {}).get("results", []):
                desc = result.get("description", "")
                # Look for "PSA 10" and a price near it
                if "psa 10" in desc.lower() or "grade 10" in desc.lower():
                    found = re.findall(r'\$(\d{1,6}(?:\.\d{2})?)', desc)
                    for p in found:
                        val = float(p)
                        if val > prices["raw"] * 0.5 and val < prices["raw"] * 20:
                            if not prices["PSA 10"]:
                                prices["PSA 10"] = val
                                print(f"  ✅ PSA 10 (from search): ${val:.2f}")
                                break
    
    # Last resort: if we have raw but missing graded, estimate
    if prices["raw"] and not prices["PSA 10"]:
        print(f"  📐 Estimating graded prices from market multipliers...")
        if not prices["PSA 10"]:
            prices["PSA 10"] = prices["raw"] * 3.0
            print(f"  📐 Est. PSA 10: ${prices['PSA 10']:.2f} (3x raw)")
        if not prices["PSA 9"]:
            prices["PSA 9"] = prices["raw"] * 1.5
            print(f"  📐 Est. PSA 9: ${prices['PSA 9']:.2f} (1.5x raw)")
        if not prices["PSA 8"]:
            prices["PSA 8"] = prices["raw"] * 1.1
            print(f"  📐 Est. PSA 8: ${prices['PSA 8']:.2f} (1.1x raw)")
    
    return prices


def calculate_roi(prices: Dict, tier_name: str) -> Dict:
    """Calculate ROI for a specific grading tier."""
    tier = GRADING_TIERS[tier_name]
    raw_price = prices.get("raw", 0) or 0
    
    investment = raw_price + tier["fee"] + tier["shipping"]
    
    roi_by_grade = {}
    for grade, prob in GRADE_PROBABILITY.items():
        graded_price = prices.get(grade, 0) or 0
        if graded_price > 0:
            profit = graded_price - investment
            roi = (profit / investment) * 100 if investment > 0 else 0
            roi_by_grade[grade] = {"roi": roi, "profit": profit, "probability": prob}
    
    expected_roi = sum(
        data["roi"] * data["probability"]
        for data in roi_by_grade.values()
    )
    
    expected_profit = sum(
        data["profit"] * data["probability"]
        for data in roi_by_grade.values()
    )
    
    return {
        "tier": tier_name,
        "fee": tier["fee"],
        "days": tier["days"],
        "investment": investment,
        "roi_by_grade": roi_by_grade,
        "expected_roi": expected_roi,
        "expected_profit": expected_profit
    }


def analyze_card(card_name: str, card_type: str = "pokemon", set_name: str = "") -> Dict:
    """Full grading ROI analysis for a card."""
    print(f"\n{'='*60}")
    print(f"TCG GRADING ROI ANALYSIS")
    print(f"Card: {card_name}")
    print(f"Type: {card_type.upper()}")
    print(f"{'='*60}")
    
    prices = get_card_prices(card_name, card_type, set_name)
    
    if not prices["raw"]:
        print("\n❌ Could not find raw card price. Analysis aborted.")
        return None
    
    print(f"\n📊 Calculating ROI for grading tiers...")
    tier_analysis = []
    for tier_name in GRADING_TIERS.keys():
        roi_data = calculate_roi(prices, tier_name)
        tier_analysis.append(roi_data)
    
    best_tier = max(tier_analysis, key=lambda x: x["expected_roi"])
    
    expected_roi = best_tier["expected_roi"]
    if expected_roi > 30:
        verdict = "✅ GRADE IT"
        color = 0x2ECC71
    elif expected_roi > 10:
        verdict = "⚠️ MARGINAL"
        color = 0xF39C12
    else:
        verdict = "❌ NOT WORTH IT"
        color = 0xE74C3C
    
    # Break-even analysis
    breakeven_grade = None
    for grade in ["PSA 8", "PSA 9", "PSA 10"]:
        graded = prices.get(grade, 0) or 0
        cheapest_investment = prices["raw"] + 20 + 10  # PSA Economy
        if graded > cheapest_investment:
            breakeven_grade = grade
            break
    
    return {
        "card_name": card_name,
        "card_type": card_type,
        "prices": prices,
        "tier_analysis": tier_analysis,
        "best_tier": best_tier,
        "verdict": verdict,
        "color": color,
        "breakeven_grade": breakeven_grade,
        "timestamp": datetime.now().isoformat()
    }


def send_discord_embed(analysis: Dict):
    """Send analysis to Discord as rich embed."""
    if not DISCORD_WEBHOOK or not analysis:
        return
    
    prices = analysis["prices"]
    best_tier = analysis["best_tier"]
    
    # Header with verdict
    description = f"**{analysis['verdict']}**\n"
    description += f"📋 Data: {prices.get('source', 'mixed').title()}"
    
    fields = []
    
    # Price overview
    price_text = f"• **Raw:** ${prices['raw']:.2f}\n"
    for grade in ["PSA 10", "PSA 9", "PSA 8"]:
        if prices.get(grade):
            multiplier = prices[grade] / prices['raw'] if prices['raw'] else 0
            price_text += f"• **{grade}:** ${prices[grade]:.2f} ({multiplier:.1f}x raw)\n"
    
    fields.append({"name": "💰 Card Prices", "value": price_text.strip(), "inline": False})
    
    # Best grading option
    best_text = f"• **Service:** {best_tier['tier']}\n"
    best_text += f"• **Fee:** ${best_tier['fee']} + ${GRADING_TIERS[best_tier['tier']]['shipping']} shipping\n"
    best_text += f"• **Total Investment:** ${best_tier['investment']:.2f}\n"
    best_text += f"• **Turnaround:** ~{best_tier['days']} business days\n"
    best_text += f"• **Expected ROI:** {best_tier['expected_roi']:.1f}%\n"
    best_text += f"• **Expected Profit:** ${best_tier['expected_profit']:.2f}"
    
    fields.append({"name": "🏆 Best Option", "value": best_text, "inline": False})
    
    # ROI breakdown by grade
    roi_text = ""
    for grade, data in best_tier["roi_by_grade"].items():
        emoji = "🟢" if data["roi"] > 0 else "🔴"
        roi_text += f"• {grade} ({int(data['probability']*100)}% chance): {emoji} {data['roi']:.1f}% ROI (${data['profit']:+.2f})\n"
    
    if roi_text:
        fields.append({"name": "📊 ROI by Grade", "value": roi_text.strip(), "inline": False})
    
    # Break-even
    if analysis["breakeven_grade"]:
        fields.append({
            "name": "⚖️ Break-Even",
            "value": f"You need at least a **{analysis['breakeven_grade']}** to profit with {best_tier['tier']}",
            "inline": False
        })
    else:
        fields.append({
            "name": "⚖️ Break-Even",
            "value": "❌ No grade level is profitable at current prices",
            "inline": False
        })
    
    # Alternative tiers comparison
    alt_text = ""
    sorted_tiers = sorted(analysis["tier_analysis"], key=lambda x: x["expected_roi"], reverse=True)[:3]
    for t in sorted_tiers:
        emoji = "🟢" if t["expected_roi"] > 0 else "🔴"
        alt_text += f"• {t['tier']}: {emoji} {t['expected_roi']:.1f}% ROI (${t['fee']} fee, ~{t['days']}d)\n"
    
    fields.append({"name": "📋 All Tiers (Top 3)", "value": alt_text.strip(), "inline": False})
    
    embed = {
        "title": f"🎴 Grading ROI: {analysis['card_name']}",
        "description": description,
        "color": analysis["color"],
        "fields": fields,
        "footer": {"text": f"Grading ROI Calculator • {analysis['card_type'].upper()} • {datetime.now().strftime('%b %d, %Y %I:%M %p')}"}
    }
    
    payload = {"embeds": [embed]}
    
    try:
        resp = requests.post(DISCORD_WEBHOOK, json=payload, timeout=10)
        if resp.status_code == 204:
            print("\n✅ Sent to Discord")
        else:
            print(f"\n⚠️  Discord error: {resp.status_code} - {resp.text[:200]}")
    except Exception as e:
        print(f"\n❌ Discord send failed: {e}")


def main():
    """Main entry point."""
    if len(sys.argv) < 2:
        print("Usage: python3 grading_roi.py 'Card Name' [pokemon|mtg] [set_name]")
        print("Examples:")
        print("  python3 grading_roi.py 'Charizard VMAX' pokemon 'Darkness Ablaze'")
        print("  python3 grading_roi.py 'The One Ring' mtg")
        sys.exit(1)
    
    card_name = sys.argv[1]
    card_type = sys.argv[2] if len(sys.argv) > 2 else "pokemon"
    set_name = sys.argv[3] if len(sys.argv) > 3 else ""
    
    analysis = analyze_card(card_name, card_type, set_name)
    
    if analysis:
        print(f"\n{'='*60}")
        print(f"VERDICT: {analysis['verdict']}")
        print(f"Best Service: {analysis['best_tier']['tier']}")
        print(f"Expected ROI: {analysis['best_tier']['expected_roi']:.1f}%")
        print(f"Expected Profit: ${analysis['best_tier']['expected_profit']:.2f}")
        print(f"{'='*60}\n")
        
        send_discord_embed(analysis)
    else:
        # Send error to Discord
        if DISCORD_WEBHOOK:
            payload = {"embeds": [{
                "title": f"❌ Grading ROI: {card_name}",
                "description": "Could not find pricing data for this card. Try being more specific (include set name).",
                "color": 0xE74C3C,
                "footer": {"text": f"Grading ROI Calculator • {datetime.now().strftime('%b %d, %Y')}"}
            }]}
            requests.post(DISCORD_WEBHOOK, json=payload, timeout=10)


if __name__ == "__main__":
    main()
