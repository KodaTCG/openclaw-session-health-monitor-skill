# Pokemon TCG Market Analytics

**One clean script. Real data. Single Discord webhook.**

## What It Does

- Analyzes your watchlist of Pokemon TCG cards daily
- Fetches live prices from TCGdex API (TCGPlayer USD + CardMarket EUR)
- Calculates trading signals: 🟢 BUY / ⭐ RISING_STAR / 🔵 HOLD / 🔪 FALLING_KNIFE / 🔴 SELL
- Sends ONE beautiful Discord message with all cards

## Quick Start

### 1. Set Environment Variables

Add to `~/.bashrc` or `~/.zshrc`:

```bash
export DISCORD_WEBHOOK_URL="https://discord.com/api/webhooks/YOUR_WEBHOOK"
export BRAVE_API_KEY="your_brave_key_here"
```

Then: `source ~/.bashrc`

### 2. Run

```bash
# Send daily report to Discord
python3 market_analytics.py

# Or explicitly:
python3 market_analytics.py --daily
```

## Discord Output Example

**📈 Pokemon TCG Market Analytics**
Feb 11, 2025

🎯 **Top Picks**
🟢 **Miraidon ex** · $20
⭐ **Pikachu ex** · €38 (7%)

**All Signals:**
🟢 Miraidon ex · **$20** · BUY
   └ Paradox Rift
🔵 Cynthia's Garchomp ex · **€237** · HOLD
   └ Destined Rivals
⭐ Pikachu ex · **€38** (7%) · RISING_STAR
   └ Scarlet & Violet
...

📊 7 cards analyzed · Data: TCGdex

## Watchlist

Edit the `WATCHLIST` in the script:

```python
WATCHLIST = [
    ("Cynthia's Garchomp ex", "Destined Rivals"),
    ("Team Rocket's Mewtwo ex", "Destined Rivals"),
    ("Charizard VMAX", ""),  # Empty = any set
    ("Miraidon ex", ""),
    ("Iron Valiant ex", ""),
    ("Pikachu ex", ""),
    ("Mew ex", ""),
]
```

## Signal Logic

| Score | Signal |
|-------|--------|
| ≥4 | 🟢 BUY |
| ≥2 | ⭐ RISING_STAR |
| -1 to 1 | 🔵 HOLD |
| ≤-2 | 🔪 FALLING_KNIFE |
| ≤-4 | 🔴 SELL |

Scoring factors:
- Price < $30: +1 | Price > $150: -1
- 7d trend > 15%: +3 | < -15%: -3
- 30d trend > 20%: +2 | < -20%: -2

## Automation (Cron)

Add to crontab (`crontab -e`):

```cron
# Daily report at 8:00 AM
0 8 * * * export DISCORD_WEBHOOK_URL="your_webhook" && export BRAVE_API_KEY="your_key" && cd /path/to/scripts && python3 market_analytics.py
```

## Files

| File | Lines | Purpose |
|------|-------|---------|
| `market_analytics.py` | ~250 | **Only file you need** |

**Total:** 250 lines (was 1,800+ lines of mess!)

## Data Sources

- **TCGdex API**: Free, live pricing (TCGPlayer + CardMarket)
- **Brave Search**: Market sentiment (optional)

## Recent Results

- ✅ 7 cards analyzed in ~30 seconds
- ✅ ONE webhook sent (not multiple)
- ✅ Real prices, no simulated data
- ✅ Cards: Garchomp €237, Mewtwo €511, Miraidon $20 BUY signal, etc.
