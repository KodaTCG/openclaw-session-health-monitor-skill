---
name: pokemon-market-report
description: Automated Pokemon TCG market analytics with real signals (BUY/SELL), comprehensive price data, and TCGPlayer links.
metadata: { "openclaw": { "emoji": "📊" } }
---

# Pokemon TCG Market Analytics

Real market intelligence with actionable signals and comprehensive data.

## What This Does

1. **Daily Analysis** - Fetches market movers, generates BUY/SELL signals
2. **Multiple Sources** - PriceCharting, PokemonPriceTracker, eBay, Brave Search
3. **Signal Types** - BUY, SELL, RISING_STAR, FALLING_KNIFE, HOLD
4. **Comprehensive Data** - TCGPlayer 30d averages, eBay prices, market deviation
5. **TCGPlayer Links** - Click card names for full analytics on TCGPlayer

## Signal Types

| Signal | Description | Action |
|--------|-------------|--------|
| **BUY** | Price below market avg OR strong momentum | Consider buying |
| **SELL** | Price above market avg OR weakening | Take profits / exit |
| **RISING_STAR** | Consistent upward trend | Building position |
| **FALLING_KNIFE** | Sustained decline | Avoid / sell |
| **HOLD** | Price stable | Keep position |

## Data Per Card

```
BUY: Archeops ($195.00) | Change: +18.0%
   TCG 30d: $185.00 | eBay: $192.00 (45 sales)
   Position: 5.2% above market avg
   Target: $224.25 | Confidence: HIGH
```

## Report Format

```
Pokemon TCG Market Analytics
February 11, 2026 | Sentiment: Bullish | 20 cards analyzed

MARKET SUMMARY
Signals: BUY: 9 | SELL: 2 | RISING: 0 | FALLING: 0

BUY SIGNALS - Undervalued / Strong Momentum
1. [Archeops](https://www.tcgplayer.com/search/pokemon?q=Archeops)
   Price: $195.00 | Change: +18.0%
   TCG 30d: $185.00 | eBay: $192.00
   Position: 5.2% above market avg
   Target: $224.25 | Confidence: HIGH

SELL SIGNALS - Overvalued / Weakening
1. [Iron Valiant ex](https://www.tcgplayer.com/search/pokemon?q=Iron+Valiant+ex)
   Price: $38.00 | Change: -2.0%
   Reason: Weakening trend: -2.0
   Target: Sell above $38.00 | Confidence: MEDIUM

METHODOLOGY
Sources: PriceCharting, PokemonPriceTracker, eBay sold, Brave Search
```

## Commands

```bash
# Daily analytics with signals
python3 scripts/market_analytics.py --daily

# Weekly performance review
python3 scripts/market_analytics.py --weekly

# Just fetch market data
python3 scripts/market_analytics.py --fetch
```

## Files

```
pokemon-market-report/
├── SKILL.md
├── scripts/
│   └── market_analytics.py     # Main analytics engine
└── data/
    ├── analytics.json          # History and selections
    └── card_images.json        # Image cache
```

## Configuration

```bash
# Price cap (max card price to analyze)
PRICE_CAP = 500.00

# Brave API key (optional, for enhanced data)
export BRAVE_API_KEY="your_key"
```

## Cron Jobs (Active)

| Job | Schedule | Purpose |
|-----|----------|---------|
| market-report-daily | 24 hrs | Generate daily analytics |
| market-report-weekly | 7 days | Weekly performance review |

## Signal Logic

**BUY Score Factors:**
- Price 8%+ below market avg: +2 points
- Price 15%+ below market avg: +3 points
- Trend UP + change > 10%: +3 points
- Trend UP + change > 5%: +2 points

**SELL Score Factors:**
- Price 8%+ above market avg: +2 points
- Price 15%+ above market avg: +3 points
- Trend DOWN + change < -5%: +3 points
- Trend DOWN + change < -2%: +2 points

## Notes

- All cards under $500 are analyzed
- Reports sent as SINGLE webhook (not batched)
- Card names are clickable links to TCGPlayer
- Data sourced from multiple real market feeds