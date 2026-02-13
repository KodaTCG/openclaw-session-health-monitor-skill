# TCG Japanese ↔ English Price Gap Monitor

**Status:** Active  
**Created:** 2026-02-12  
**Owner:** Koda 🐻 for Pro (James)

## Purpose

Monitor price differences between Japanese and English versions of Pokémon TCG cards. Japanese cards are typically 50-70% cheaper raw, making them ideal for the "Grab & Slab" strategy: buy JP raw → grade → sell slabbed.

## What It Does

1. **Price Gap Monitor** (`jp_en_gap_monitor.py`)
   - Tracks watchlist of high-value cards
   - Fetches JP and EN prices (raw + PSA 10)
   - Calculates price gap percentage
   - Identifies "Grab & Slab" profit opportunities
   - Runs twice weekly via cron

2. **Gap History Tracker** (`gap_history.json`)
   - Historical price gap data
   - Trend analysis (widening/narrowing)
   - Alerts on sudden gap changes

## Strategy: "Grab & Slab"

**The Play:**
1. Buy Japanese raw card (50-70% cheaper than EN)
2. Send to PSA for grading ($20-35)
3. Sell Japanese PSA 10 (holds 80%+ of EN PSA 10 value)
4. Profit = JP PSA 10 price - (JP raw + grading fee + shipping)

**Best Opportunities:**
- JP raw >40% cheaper than EN raw
- JP PSA 10 within 80% of EN PSA 10 value
- Expected grading ROI >50%

## Data Sources

- **eBay Sold Listings:** JP & EN raw/graded prices
- **Brave Search:** Market research
- **Discord Webhook:** Rich embed alerts

## Watchlist (High-Value Chase Cards)

**Sword & Shield Era:**
- Charizard VMAX (various sets)
- Umbreon VMAX (alt art)
- Moonbreon (Umbreon V alt art)
- Mew VMAX (alt art)
- Rayquaza VMAX (alt art)
- Giratina VSTAR (alt art)
- Pikachu VMAX

**Scarlet & Violet:**
- Cynthia's Garchomp ex SIR
- Iono SAR
- Lillie's Full Force
- Current mega evolution chase cards

## Signal Logic

| Signal | Criteria |
|--------|----------|
| 🔥 **HOT GAP** | JP >50% cheaper than EN |
| 📊 **MODERATE** | JP 30-50% cheaper |
| ⚖️ **NARROW** | JP <30% cheaper |

**Grab & Slab Verdict:**
- ✅ **BUY JP** — Expected ROI >50%
- ⚠️ **CONSIDER** — Expected ROI 25-50%
- ❌ **SKIP** — Expected ROI <25%

## Usage

```bash
# Run gap monitor
python3 scripts/jp_en_gap_monitor.py

# Check specific card
python3 scripts/jp_en_gap_monitor.py "Umbreon VMAX alt art"
```

## Cron Schedule

```cron
# JP/EN Gap Monitor - Mondays & Thursdays at 10:30 AM
30 10 * * 1,4 export DISCORD_WEBHOOK_URL="..." && cd /home/profeeder/.openclaw/workspace/skills/tcg-jp-en-gap-monitor/scripts && python3 jp_en_gap_monitor.py >> /tmp/jp_en_gap.log 2>&1
```

## Discord Output

Rich embeds with:
- Card name
- JP Raw vs EN Raw ($ and % gap)
- JP PSA 10 vs EN PSA 10 ($ and % gap)
- Grab & Slab profit estimate
- Signal (🔥/📊/⚖️)
- Trend indicator (↗️ widening, ↘️ narrowing, → stable)

## Files

```
tcg-jp-en-gap-monitor/
├── SKILL.md
├── scripts/
│   ├── jp_en_gap_monitor.py    # Main monitor
│   └── gap_history.json        # Historical data
└── references/
    └── jp-en-strategy.md       # Grab & Slab guide
```

## Technical Notes

- eBay scraping: Search "[card] japanese raw" vs "[card] english raw"
- Rate limiting: 1 second between eBay calls
- Historical tracking: JSON file with timestamps
- Alert on gap changes >10% week-over-week
- Discord embed colors: Blue (comparison), Green (hot gap), Yellow (moderate), Red (narrow)

## Example Output

```
🎴 Umbreon VMAX Alt Art
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📊 Raw Prices:
  EN: $180.00
  JP: $75.00
  Gap: 58.3% 🔥 HOT GAP

💎 PSA 10 Prices:
  EN: $450.00
  JP: $380.00
  Gap: 15.6% (JP holds 84.4% of EN value)

💰 Grab & Slab Profit:
  Buy JP Raw: $75.00
  Grading (PSA Value): $35.00
  Shipping: $10.00
  ─────────────────────
  Total Investment: $120.00
  
  Sell JP PSA 10: $380.00
  Expected Profit: $260.00
  Expected ROI: 216.7% ✅ BUY JP

📈 Trend: ↗️ Gap widening (+5.2% vs last week)
```
