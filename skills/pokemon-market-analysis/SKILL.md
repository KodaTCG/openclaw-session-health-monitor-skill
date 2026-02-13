---
name: pokemon-market-analysis
description: Analyze Pokémon TCG market data using Brave Search, eBay scraping, and Bulbagarden image extraction. Sends rich Discord embeds with card images via webhook. Use when checking prices, trends, or generating buy/hold/avoid signals.
metadata: { "openclaw": { "emoji": "📈" } }
---

# Pokémon TCG Market Analysis

**Working Implementation:** Uses Brave API + web_fetch → Discord webhook with images

## Quick Start

```bash
# Via OpenClaw CLI (recommended)
openclaw run analyze-card "Cynthia's Garchomp ex" "Destined Rivals" "SIR"

# Direct Python script
python3 scripts/market_analysis.py "Team Rocket's Giovanni" "Destined Rivals" "SIR"
```

## Workflow

1. **Brave Search** → Find card info, prices, links
2. **Web Fetch** → Scrape eBay sold listings for pricing data
3. **Bulbagarden** → Get official card image
4. **Discord CDN** → Upload image → get CDN URL
5. **Webhook** → Send rich embed with image

## Prerequisites

```bash
export BRAVE_API_KEY="your-brave-api-key"
```

## Capabilities

- ✅ **Brave Search API** - Structured web search (configured Feb 11, 2026)
- ✅ **eBay Price Scraping** - Pull sold listings for market data
- ✅ **Official Card Images** - Bulbagarden Archives (reliable, 1MB+)
- ✅ **Discord Webhooks** - Rich embeds with card images
- ✅ **Auto Image Upload** - Download → Discord CDN → embed
- ✅ **Price Statistics** - Avg, median, min, max, p25, p75, buy target

## Output Format (Discord Embed)

```
🎴 Cynthia's Garchomp ex (SIR)
━━━━━━━━━━━━━━━━━━━━━━━
📋 Set: Destined Rivals (232/182)      ✨ Rarity: Special Illustration Rare
📊 Signal: 🟢 BUY
💰 Market Price: $192 - $228
📈 Trend: 📉 DOWN
📊 Count: 59 sales     📊 Avg: $251.62
🎯 Buy Target: Under $200
💡 Analysis: Strong buy signal...

[Card Image]
━━━━━━━━━━━━━━━━━━━━━━━
Via eBay Sold • Brave Search • Feb 11, 2026
```

## Signal Generation

| Signal | Criteria |
|--------|----------|
| **🟢 BUY** | Avg < Median × 0.9 (price below historical median) |
| **🟡 HOLD** | Avg within 10% of median |
| **🔴 AVOID** | Avg > Median × 1.1 (inflated prices) |
| **🔵 WATCH** | Limited data (< 10 sales) |

## Image Sources (Priority)

1. **Bulbagarden Archives** - Most reliable
   - Search Bulbapedia → Find File:XXX.jpg → Extract hash → Construct URL
   
2. **eBay Listings** - Fallback
   - Fetch listing page → Extract `i.ebayimg.com/images/g/.../s-l1600.jpg`
   - Note: May show backs/inconsistent images

3. **Pokemon.com TCG Gallery** - Official but JS-rendered
   - URL pattern: `pokemon.com/us/pokemon-tcg/pokemon-cards/series/{set}/{num}/`

## Discord Embed Schema

```json
{
  "embeds": [{
    "title": "🎴 Card Name (Rarity)",
    "url": "ebay_search_link",
    "color": 10181046,
    "image": {"url": "discord_cdn_url"},
    "fields": [
      {"name": "📋 Set", "value": "Set (num)", "inline": true},
      {"name": "✨ Rarity", "value": "Rarity Type", "inline": true},
      {"name": "📊 Signal", "value": "🟢 BUY", "inline": true},
      {"name": "💰 Market Price", "value": "$XXX - $YYY", "inline": false},
      {"name": "📈 Trend", "value": "📉 DOWN", "inline": true},
      {"name": "📊 Count", "value": "N sales", "inline": true},
      {"name": "📊 Avg", "value": "$XX.XX", "inline": true},
      {"name": "🎯 Buy Target", "value": "**Under $XXX**", "inline": false},
      {"name": "💡 Analysis", "value": "Market insight...", "inline": false}
    ],
    "footer": {"text": "Source • Date"}
  }]
}
```

## Integration Points

| Component | Tool | Status |
|-----------|------|--------|
| Web Search | `web_search` (Brave) | ✅ Working |
| Page Fetch | `web_fetch` (HTTP) | ✅ Working |
| Image Upload | `curl` to webhook | ✅ Working |
| Discord | Webhook + CDN | ✅ Working |

## Configuration

```json
// Required env vars
BRAVE_API_KEY=xxx

// Hardcoded (workspace)
DISCORD_WEBHOOK_URL=https://discord.com/api/webhooks/...
```

## Usage Examples

```bash
# SIR cards
python3 scripts/market_analysis.py "Team Rocket's Giovanni" "Destined Rivals" "SIR"
python3 scripts/market_analysis.py "Cynthia's Garchomp ex" "Destined Rivals" "SIR"

# Regular cards
python3 scripts/market_analysis.py "Charizard VMAX" "Shining Fates" "Ultra Rare"
python3 scripts/market_analysis.py "Pikachu Illustration Rare" "Vivid Voltage" "IR"
```

## Known Limitations

- **Pokemon TCG API** - Currently timeout/unavailable
- **TCGPlayer** - JS-rendered, images blocked
- **Image Cache** - Not implemented (cleanup on send)
- **Auth** - Requires Brave API key

## File Structure

```
pokemon-market-analysis/
├── SKILL.md              # This file
├── scripts/
│   ├── market_analysis.py   # Main implementation
│   └── ...
└── references/
    ├── signal-logic.md
    └── tcg-api.md
```

## References

- TOOLS.md (workspace) - Updated with full workflow docs
- pokemon-discord-notifier - For notification templates