# MTG Market Monitor

**Status:** 🟢 Production  
**Created:** 2026-02-12  
**Owner:** Koda 🐻  
**Purpose:** Daily price tracking and signals for valuable MTG cards

## Overview

Daily market monitoring for a curated watchlist of Magic: The Gathering cards, covering:
- Commander staples (competitive playables)
- Standard chase cards (current meta)
- Reserved List classics (investment-grade)

Fetches real-time prices from Scryfall API (TCGPlayer USD + CardMarket EUR) and tracks trends over time.

## Features

✅ **Multi-Market Pricing:** TCGPlayer (USD) + CardMarket (EUR)  
✅ **Price Change Tracking:** Compare today vs yesterday with % change  
✅ **BUY/HOLD/SELL Signals:** Algorithmic recommendations based on trends  
✅ **Discord Rich Embeds:** Color-coded signals with direct links  
✅ **Historical Tracking:** JSON-based price history storage  

## Watchlist (15 Cards)

### Commander Staples
1. **Rhystic Study** — Blue card draw engine
2. **Smothering Tithe** — White ramp staple
3. **Esper Sentinel** — White value engine
4. **Dockside Extortionist** — Red combo piece
5. **Ragavan, Nimble Pilferer** — Red aggro staple

### Standard Chase Cards
6. **Sheoldred, the Apocalypse** — Black bomb
7. **Atraxa, Grand Unifier** — Multicolor value
8. **Cavern of Souls** — Universal land
9. **The One Ring** — Colorless protection
10. **Orcish Bowmasters** — Black removal/value

### Reserved List
11. **Gaea's Cradle** — Green power ramp
12. **Mox Diamond** — Fast mana artifact
13. **Wheel of Fortune** — Red card advantage
14. **Underground Sea** — Black/Blue dual land
15. **Tropical Island** — Blue/Green dual land

## Data Sources

- **Primary:** Scryfall API (`https://api.scryfall.com/cards/named?exact={name}`)
- **Pricing:** `prices.usd` (TCGPlayer) + `prices.eur` (CardMarket)
- **Metadata:** Rarity, set, legality, image URLs

## Signal Logic

| Signal | Color | Criteria |
|--------|-------|----------|
| 🟢 **BUY** | Green (0x2ECC71) | Price down >5% from yesterday |
| 🟡 **HOLD** | Yellow (0xF39C12) | Price within ±5% |
| 🔴 **SELL** | Red (0xE74C3C) | Price up >10% (overbought) |

## Discord Output Format

**Rich Embed:**
```
📊 MTG Daily Market Report — Feb 12, 2026

🟢 BUY Signals:
• Rhystic Study — $38.50 (↓7.2%) | TCG: $38.50 | CM: €34.20
• Mox Diamond — $620.00 (↓5.8%) | TCG: $620 | CM: €580

🟡 HOLD:
• The One Ring — $85.00 (↑2.1%) | TCG: $85 | CM: €78

🔴 SELL:
• Dockside Extortionist — $92.00 (↑12.5%) | TCG: $92 | CM: €85

Links: [Scryfall] [TCGPlayer]
```

## Files

```
mtg-market-monitor/
├── SKILL.md                    # This file
└── scripts/
    ├── mtg_market_monitor.py   # Main monitoring script
    └── price_history.json       # Historical price data
```

## Usage

### Manual Run
```bash
cd /home/profeeder/.openclaw/workspace/skills/mtg-market-monitor/scripts
export DISCORD_WEBHOOK_URL="..."
python3 mtg_market_monitor.py
```

### Automated (Cron)
```cron
# Daily at 8:30 AM
30 8 * * * export DISCORD_WEBHOOK_URL="..." && cd /home/profeeder/.openclaw/workspace/skills/mtg-market-monitor/scripts && python3 mtg_market_monitor.py >> /tmp/mtg_market.log 2>&1
```

## API Reference

**Scryfall Card Lookup:**
```bash
curl "https://api.scryfall.com/cards/named?exact=Rhystic+Study"
```

**Response (relevant fields):**
```json
{
  "name": "Rhystic Study",
  "set_name": "Commander Masters",
  "prices": {
    "usd": "38.50",
    "eur": "34.20"
  },
  "scryfall_uri": "https://scryfall.com/card/...",
  "purchase_uris": {
    "tcgplayer": "https://...",
    "cardmarket": "https://..."
  }
}
```

## Error Handling

- **API Timeout:** Retry once with 5s delay
- **Missing Price:** Skip card, log warning
- **Rate Limiting:** Scryfall allows ~10 req/sec (we send 15/run = safe)

## Maintenance

- **Watchlist Updates:** Edit `WATCHLIST` in `mtg_market_monitor.py`
- **Signal Tuning:** Adjust thresholds in `calculate_signal()` function
- **Price History:** Auto-prunes entries >90 days old

## Notes

- No API key needed (Scryfall is free)
- Respects Scryfall rate limits (50-100ms delay between requests)
- Stores only latest price per card per day (no intraday tracking)
- Discord embeds use bullet lists (not tables) for mobile compatibility
