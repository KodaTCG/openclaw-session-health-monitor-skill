# TCG Set Release Price Tracker

**Status:** 🟢 Production  
**Created:** 2026-02-12  
**Owner:** Koda 🐻  
**Purpose:** Track new set prices to detect the optimal buying window (price floor)

## Overview

**Problem:** Chase cards from new sets start high, crash fast, then stabilize. Buy too early = overpay. Buy too late = miss the floor.

**Solution:** Daily price tracking with algorithmic floor detection.

**Output:** Discord alerts telling you when to buy or wait.

## How It Works

1. **Track Daily:** Record prices for chase cards from recent sets
2. **Calculate Trend:** Measure daily % change
3. **Detect Floor:** When price stabilizes (<2% change for 3+ days)
4. **Alert:** Send BUY signal or "still falling" warning

## Currently Tracked Sets

### Pokémon (2026)
- **Mega Evolution: Ascended Heroes** (Released Jan 30, 2026)
  - Tracking: Cynthia's Garchomp ex SIR, Umbreon VMAX Rainbow, etc.
- **Destined Rivals** (Released Oct 2025 - mature set)
  - Tracking: High-value SIRs
- **Phantasmal Flames** (Released Jul 2025 - mature set)
  - Watch for late appreciation

### Magic: The Gathering (2026)
- **Lorwyn Eclipsed** (Released Jan 23, 2026)
  - Tracking: Mythics, special lands
- **Teenage Mutant Ninja Turtles** (Releasing Mar 6, 2026)
  - Pre-release tracking (add on Mar 6)

## Price Floor Detection Logic

**Daily Analysis:**
```
IF price_change > -5%:
    🟢 "Still falling — WAIT"
ELIF -5% <= price_change < -2%:
    🟡 "Declining — Monitor closely"
ELIF -2% <= price_change < 2%:
    IF stable_for >= 3 days:
        ✅ "FLOOR HIT — BUY WINDOW OPEN"
    ELSE:
        🟡 "Stabilizing — Wait 1-2 more days"
ELIF price_change >= 2%:
    📈 "Recovering — May have missed floor"
```

**Visual Signals:**
- ⚠️ **Still Falling** (Red) — Price dropped >5% today
- 📉 **Declining** (Yellow) — Price dropped 2-5% today
- ✅ **Floor Hit** (Green) — Price stable <2% for 3+ days
- 📈 **Recovering** (Blue) — Price rising after floor

## Discord Output Format

**Daily Report:**
```
🎴 TCG Price Tracker — Feb 12, 2026

🟢 BUY SIGNALS (Floor Hit):
• Cynthia's Garchomp ex (SIR) — $145 (stable 3 days) ← BUY NOW
• The One Ring (Borderless) — $92 (stable 4 days) ← GOOD BUY

⚠️ STILL FALLING (Wait):
• Umbreon VMAX (Rainbow) — $89 (↓8.2% today)
• Sheoldred, the Apocalypse — $78 (↓6.1% today)

📉 DECLINING (Monitor):
• Atraxa, Grand Unifier — $11 (↓3.5% today)

📈 RECOVERING (Missed Floor?):
• Ragavan, Nimble Pilferer — $40 (↑4.2% today)

[View Price History]
```

**Individual Card Alert (when floor detected):**
```
✅ PRICE FLOOR DETECTED

Card: Cynthia's Garchomp ex (SIR)
Set: Mega Evolution: Ascended Heroes

Current Price: $145.00
7-Day Change: ↓15.2%
Floor Detected: 3 days stable (<2% daily change)

💡 Recommendation: BUY NOW
Price has stabilized. Likely won't drop further.

Price History (Last 7 Days):
Feb 05: $171 (release spike)
Feb 06: $165 (↓3.5%)
Feb 07: $158 (↓4.2%)
Feb 08: $150 (↓5.1%)
Feb 09: $148 (↓1.3%) ← stabilizing
Feb 10: $146 (↓1.4%) ← stable
Feb 11: $145 (↓0.7%) ← FLOOR

[eBay Link] | [TCGPlayer Link]
```

## Files

```
tcg-price-tracker/
├── SKILL.md                    # This file
├── scripts/
│   ├── price_tracker.py        # Main tracking script
│   └── price_data.json         # Historical price data
└── references/
    └── set-calendar.md         # 2026 release calendar
```

## Usage

### Manual Run
```bash
cd /home/profeeder/.openclaw/workspace/skills/tcg-price-tracker/scripts
export DISCORD_WEBHOOK_URL="..."
export BRAVE_API_KEY="..."
python3 price_tracker.py
```

### Automated (Cron)
```cron
# Daily at 9 AM
0 9 * * * export DISCORD_WEBHOOK_URL="..." BRAVE_API_KEY="..." && cd /home/profeeder/.openclaw/workspace/skills/tcg-price-tracker/scripts && python3 price_tracker.py >> /tmp/price_tracker.log 2>&1
```

## Price Data Format

**price_data.json:**
```json
{
  "cynthias-garchomp-ex-sir": {
    "card_name": "Cynthia's Garchomp ex",
    "set": "Mega Evolution: Ascended Heroes",
    "rarity": "SIR",
    "game": "pokemon",
    "release_date": "2026-01-30",
    "prices": {
      "2026-02-05": 171.00,
      "2026-02-06": 165.00,
      "2026-02-07": 158.00,
      "2026-02-08": 150.00,
      "2026-02-09": 148.00,
      "2026-02-10": 146.00,
      "2026-02-11": 145.00
    },
    "floor_detected": "2026-02-11",
    "floor_price": 145.00
  }
}
```

## Tracked Cards (Initial List)

### Pokémon
**Mega Evolution: Ascended Heroes:**
- Cynthia's Garchomp ex (SIR)
- Umbreon VMAX (Rainbow Rare)
- Pikachu ex (Full Art)
- Charizard ex (Special Art)

**Destined Rivals:**
- Lillie's Clefairy ex (SIR)
- Erika's Vileplume ex (SIR)

### MTG
**Lorwyn Eclipsed:**
- Ashiok, Wicked Manipulator (Mythic)
- Scapeshift (Mythic Reprint)
- Windswept Heath (Borderless)

## Data Sources

- **Pokémon:** eBay sold listings (via Brave search + scraping)
- **MTG:** Scryfall API (TCGPlayer prices)

## Maintenance

**Add New Set:**
1. Add cards to tracking list in `price_tracker.py`
2. Update `references/set-calendar.md`
3. Run manually to seed initial prices

**Remove Mature Sets:**
- After 90 days, move to "archive" (or remove from daily tracking)
- Keep data in price_data.json for historical reference

## Notes

- Typical price floor timeline: 7-14 days after release for Standard sets
- Premium sets (special editions) may take 30+ days
- Reserved List / high-demand cards may never hit a "floor" (just keep rising)
- Use in conjunction with EV calculator for sealed vs singles decisions
