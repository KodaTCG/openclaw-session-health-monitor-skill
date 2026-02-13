# Pokémon TCG Restock Monitor

Python backend for monitoring Pokémon TCG restocks across Walmart, Target, and Pokémon Center.

## Installation

```bash
cd skills/pokemon-restock-monitor/scripts
pip install -r requirements.txt
```

## Environment Variables

Set these in your environment or `.env` file:

| Variable | Required | Description |
|----------|----------|-------------|
| `DISCORD_WEBHOOK_URL` | Yes | Discord webhook URL for notifications |
| `DISCORD_BOT_TOKEN` | For bot mode | Discord bot token for command handling |
| `EBAY_APP_ID` | Optional | eBay API client ID |
| `EBAY_CERT_ID` | Optional | eBay API client secret |
| `EBAY_DEV_ID` | Optional | eBay developer ID |
| `POKEMONTCG_API_KEY` | Optional | Pokémon TCG API key |

## Running

### Retailer Monitoring Only (restocks, stock changes)

```bash
python monitor.py --mode poll
```

### Discord Bot Only (for opt-in commands)

```bash
python monitor.py --mode discord
```

### Full Monitoring (retailers + social via Nitter)

```bash
python monitor.py --mode all
```

### Both

```bash
python monitor.py --mode both
```

## Social Monitoring (Nitter)

Instead of Twitter API, we use **Nitter RSS feeds** - free, no auth required:

| Account | Nitter URL |
|---------|------------|
| @PokemonRestocks | nitter.net/PokemonRestocks/rss |
| @PokeTCGAlerts | nitter.net/PokeTCGAlerts/rss |

Automatically monitors for keywords like "restock", "available", "drop", etc.

## Polling Behavior

The monitor uses adaptive polling based on restock patterns:

| Mode | Interval | When |
|------|----------|------|
| Hot | 35s | Walmart 7-9 AM, Target Tue/Thu/Fri 8-11 AM, Pokémon Center 8 AM-12 PM |
| Warm | 60s | Daytime (7 AM - 11 PM) weekdays |
| Cold | 5min | Late night (11 PM - 7 AM), weekends |

## Category Pages Monitored

- **Walmart:** `walmart.com/browse/collectibles/pokemon-cards/` (Walmart-only filter)
- **Target:** `target.com/c/collectible-trading-cards-hobby-collectibles-toys/pokemon/`
- **Pokémon Center:** `pokemoncenter.com/category/new-releases?category=trading-card-game`

## Notification Commands

Users can opt into @mentions by messaging in Discord:

| Command | Effect |
|---------|--------|
| `add pokemon alerts` | Opt into all alert types |
| `add restock pings` | Opt into restock mentions |
| `add queue pings` | Opt into queue mentions |
| `add deal pings` | Opt into eBay deal mentions |
| `remove all pings` | Remove all alert mentions |
| `my alert preferences` | Show your current settings |

## Files Created

```
pokemon-restock-monitor/
├── SKILL.md
├── requirements.txt
├── scripts/
│   ├── monitor.py          # Main monitoring + Discord bot
│   ├── install.sh          # Installation script
│   └── start.sh            # Start script
└── references/
    ├── ...
```

## Notes

- Pokémon Center requires JavaScript rendering (consider using Playwright/Selenium)
- Retailer HTML structures change periodically — selectors may need updates
- Respect rate limits — the adaptive intervals help reduce detection