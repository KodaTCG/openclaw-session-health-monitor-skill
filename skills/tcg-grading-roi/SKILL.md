# TCG Grading ROI Calculator

**Status:** Active  
**Created:** 2026-02-12  
**Owner:** Koda 🐻 for Pro (James)

## Purpose

Calculate whether sending a card to PSA/BGS/CGC for grading is profitable. Compares raw vs graded prices, subtracts grading costs, and provides clear BUY/HOLD/AVOID recommendations.

## What It Does

1. **Grading ROI Calculator** (`grading_roi.py`)
   - Input: Card name (Pokémon or MTG)
   - Fetches RAW card price (eBay sold or Scryfall)
   - Fetches GRADED prices (PSA 8, 9, 10)
   - Calculates ROI for each grading tier
   - Accounts for probability distributions (PSA 10 ~20%, PSA 9 ~50%, PSA 8 ~30%)
   - Outputs: Expected ROI, break-even grade, verdict

2. **Grading Opportunities Scanner** (`grading_scanner.py`)
   - Scans existing watchlists (Pokémon + MTG)
   - Identifies cards with highest raw→graded gaps
   - Weekly report: Top 5 grading opportunities

## Data Sources

- **eBay Sold Listings:** Raw & graded prices
- **Scryfall API:** MTG card data
- **Brave Search:** Market research fallback
- **Discord Webhook:** Rich embed output

## Grading Cost Tiers

| Service | Fee | Turnaround |
|---------|-----|------------|
| PSA Economy | $20 | 65+ days |
| PSA Value | $35 | 45+ days |
| PSA Regular | $75 | 20+ days |
| PSA Express | $150 | 10+ days |
| BGS Standard | $25 | 50+ days |
| BGS Express | $100 | 10+ days |
| CGC Standard | $20 | 50+ days |

*Shipping: ~$10 each way*

## Grade Probability Model

For modern pack-fresh cards:
- **PSA 10:** 20% chance
- **PSA 9:** 50% chance
- **PSA 8 or below:** 30% chance

Expected ROI = Σ(probability × ROI at grade)

## Signal Logic

| Verdict | Criteria |
|---------|----------|
| ✅ **GRADE IT** | Expected ROI > 30% |
| ⚠️ **MARGINAL** | Expected ROI 10-30% |
| ❌ **NOT WORTH IT** | Expected ROI < 10% |

## Usage

```bash
# Analyze a single card
python3 scripts/grading_roi.py "Cynthia's Garchomp ex"

# Weekly scanner (auto-run via cron)
python3 scripts/grading_scanner.py
```

## Cron Schedule

```cron
# Grading Opportunities Scanner - Fridays at 11:00 AM
0 11 * * 5 export DISCORD_WEBHOOK_URL="..." && cd /home/profeeder/.openclaw/workspace/skills/tcg-grading-roi/scripts && python3 grading_scanner.py >> /tmp/grading_scanner.log 2>&1
```

## Discord Output

Rich embeds with:
- Card name + image
- Raw price
- Graded prices (PSA 8/9/10)
- Best grading service recommendation
- Expected ROI %
- Clear verdict with emoji
- Break-even grade analysis

## Files

```
tcg-grading-roi/
├── SKILL.md
├── scripts/
│   ├── grading_roi.py          # Main calculator
│   └── grading_scanner.py      # Weekly scanner
└── references/
    └── grading-costs.md        # Fee schedules
```

## Technical Notes

- eBay scraping: `web_fetch` → parse HTML for prices
- Rate limiting: 1 second between eBay calls
- Graceful handling of missing data
- Discord embed colors: Green (grade it), Yellow (marginal), Red (avoid)
- Uses same patterns as existing Pokémon market analysis skill
