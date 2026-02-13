# TCG Sealed Product EV Calculator

**Status:** 🟢 Production  
**Created:** 2026-02-12  
**Owner:** Koda 🐻  
**Purpose:** Calculate Expected Value (EV) of sealed booster boxes for MTG and Pokémon

## Overview

Helps collectors decide: **"Should I open this box or sell it sealed?"**

Calculates the **Expected Value (EV)** of booster boxes by:
1. Fetching all cards in a set + their market prices
2. Applying pull rate probabilities by rarity
3. Summing expected value per pack × packs per box
4. Comparing to current sealed box price

**Output:** "+EV (worth opening)" or "-EV (better to sell sealed)"

## Supported Games

### Magic: The Gathering
- **Data Source:** Scryfall API (set queries + bulk data)
- **Pull Rates:** Standard 15-card booster (1 rare/mythic, 3 uncommon, 10 common, 1 land)
- **Box Configuration:** 36 packs per box (24 for some specialty sets)

### Pokémon TCG
- **Data Source:** Brave Search + eBay price scraping
- **Pull Rates:** Modern sets (5 commons, 3 uncommons, 2 reverse holos, 1 rare/holo/ex/etc.)
- **Box Configuration:** 36 packs per box (10 cards per pack)

## EV Formula

```
EV = Σ (card_price × probability_of_pulling)

For MTG booster box (36 packs):
  EV_box = 36 × (EV_rare + EV_uncommon + EV_common)
  
  Where:
    EV_rare = Σ(rare_price × 1/N_rares) + Σ(mythic_price × 1/(N_mythics × 7.4))
    EV_uncommon = Σ(uncommon_price × 3/N_uncommons)
    EV_common = negligible (<$1 threshold)
```

**Key Simplifications:**
- Only count cards worth **>$1** (bulk is effectively $0)
- Ignore foils/special treatments (variance is too high)
- Use median prices (more stable than TCGPlayer "market" price)

## Pull Rate Reference

### MTG Standard Booster
| Slot | Count | Rate |
|------|-------|------|
| Rare | 1 | ~87% rare, ~13% mythic (1/7.4) |
| Uncommon | 3 | Equal distribution |
| Common | 10 | Equal distribution |
| Foil | ~1/3 packs | Skip (too variable) |

### Pokémon Standard Booster (Scarlet & Violet era)
| Slot | Count | Rate |
|------|-------|------|
| Common | 5 | Equal distribution |
| Uncommon | 3 | Equal distribution |
| Reverse Holo | 1 | Any rarity (skip for simplicity) |
| Rare/Holo/Ultra | 1 | ~70% rare, ~20% holo rare, ~5% ultra rare, ~5% secret |

## Usage

### Command-Line
```bash
cd /home/profeeder/.openclaw/workspace/skills/tcg-sealed-ev-calculator/scripts

# MTG set
python3 sealed_ev_calculator.py --game mtg --set "Wilds of Eldraine" --box-price 120

# Pokémon set
python3 sealed_ev_calculator.py --game pokemon --set "Mega Evolution: Ascended Heroes" --box-price 140
```

### Automated (Cron)
```cron
# Weekly on Wednesdays at 10 AM
0 10 * * 3 export DISCORD_WEBHOOK_URL="..." && cd /home/profeeder/.openclaw/workspace/skills/tcg-sealed-ev-calculator/scripts && python3 sealed_ev_calculator.py --auto >> /tmp/sealed_ev.log 2>&1
```

**Auto Mode:** Checks latest 2-3 sets for each game

## Discord Output Format

**Rich Embed (per set):**
```
📦 Wilds of Eldraine Booster Box EV

💰 Expected Value: $132.45
📦 Box Price: $120.00
📊 EV Ratio: 110% (+EV)

🟢 VERDICT: WORTH OPENING (+$12.45 profit)

Top Chase Cards:
• Restless Cottage (Borderless) — $24.50 (2.8% pull rate)
• Beseech the Mirror — $18.20 (5.4% pull rate)
• Virtue of Loyalty — $12.00 (5.4% pull rate)

⚠️ Note: EV assumes selling singles at market price. Bulk/fees not included.

[View Set on Scryfall] | [TCGPlayer Box Price]
```

**Color Coding:**
- 🟢 Green (0x2ECC71): EV > 110% of box price (good to open)
- 🟡 Yellow (0xF39C12): EV 90-110% (marginal)
- 🔴 Red (0xE74C3C): EV < 90% (sell sealed)

## Files

```
tcg-sealed-ev-calculator/
├── SKILL.md                        # This file
├── scripts/
│   ├── sealed_ev_calculator.py     # Main EV calculator
│   └── ev_cache.json               # Cached EV results (auto-expires)
└── references/
    └── pull-rates.md               # Documented pull rates by set type
```

## API Reference

### Scryfall Set Query
```bash
# Get all cards in a set
curl "https://api.scryfall.com/cards/search?q=set:woe"
```

### eBay Price Scraping (Pokémon)
```bash
# Sold listings for a card
https://www.ebay.com/sch/i.html?_nkw=pokemon+card+name&LH_SOLD=1&LH_COMPLETE=1
```

## Limitations

❌ **Foils/Alt Arts:** Not factored in (adds variance, not expected value)  
❌ **Sealed Box Premium:** Doesn't account for long-term appreciation of sealed product  
❌ **Selling Fees:** Assumes you can move singles at full market price (unrealistic)  
❌ **Pull Rate Variance:** Uses average rates (your box may vary)  

**Bottom Line:** EV is a **guideline**, not a guarantee. Use for decision support, not gospel.

## Maintenance

- **Pull Rates:** Update `references/pull-rates.md` when new set types release
- **Set List:** Auto mode checks latest sets via Scryfall API
- **Cache Expiry:** EV cache auto-purges after 7 days (prices drift)

## Notes

- MTG pull rates are well-documented and stable
- Pokémon pull rates vary wildly by set era (use published data or community averages)
- EV typically negative for Standard sets (designed that way)
- EV positive for older/premium sets (singles appreciate faster than sealed)
- Always factor in **joy of opening** vs pure financial EV
