---
name: pokemon-social-monitor
description: Monitor X/Twitter accounts @PokemonRestocks and @PokeTCGAlerts for restock announcements via Brave Search API. Parses dates/times from results and schedules reminder notifications (24h and 30min提前). Works with pokemon-discord-notifier for alerts.
metadata: { "openclaw": { "emoji": "🐦" } }
---

# X/Twitter Social Monitor (Brave Search)

Monitor Pokémon TCG restock accounts using Brave Search API instead of Nitter.

## Quick Start

```bash
# Run monitor (checks every 5 minutes)
python3 scripts/social_monitor.py

# Check once and exit
python3 scripts/social_monitor.py --check-now

# Test Discord webhook
python3 scripts/social_monitor.py --test-discord
```

## Prerequisites

```bash
export BRAVE_API_KEY="your-brave-api-key"
export DISCORD_WEBHOOK_URL="your-webhook-url"
```

Or add to `skills/.env`:
```
BRAVE_API_KEY=xxx
DISCORD_WEBHOOK_URL=https://discord.com/api/webhooks/...
```

## Monitored Accounts (Search Queries)

| Account | Search Query | Focus |
|---------|--------------|-------|
| @PokemonRestocks | `PokemonRestocks pokemon tcg restock` | General restocks |
| @PokeTCGAlerts | `PokeTCGAlerts pokemon tcg` | TCG-specific alerts |

## Brave Search Pattern

Instead of Nitter RSS, we search for recent posts:

```python
query = "from:{account} pokemon tcg restock"
results = brave_search(query, count=10)
```

## Keywords to Detect

```
restock, available, in stock, drop, released, online now,
buy now, limited, sold out, back in stock, shipping,
launch, early access, exclusive, coming, tomorrow
```

## Output Format

```json
{
  "account": "@PokemonRestocks",
  "title": "Prismatic Evolutions Box up at Sam's Club!",
  "url": "https://x.com/PokemonRestocks/status/...",
  "description": "Full tweet/announcement text...",
  "has_date": true,
  "timestamp": "2026-02-11T09:00:00Z"
}
```

## Scheduling

When content contains future date/time:
- **24 hours before:** Send reminder alert
- **30 minutes before:** Send "GO NOW" alert

Reminders stored in `data/reminders.json` for cron job processing.

## Integration

- **Discord notifier:** Forwards alerts via pokemon-discord-notifier
- **Discord webhook:** Sends rich embeds with account, content, link
- **Crons:** Schedule reminder notifications from `reminders.json`

## File Structure

```
pokemon-social-monitor/
├── SKILL.md
├── scripts/
│   └── social_monitor.py     # Main implementation (Brave Search)
├── references/
│   ├── nitter-feeds.md       # Legacy Nitter notes
│   └── date-parsing.md       # Date/time extraction patterns
└── data/
    └── reminders.json        # Scheduled reminders
```

## Discord Embed Format

```
🐦 Restock Alert Detected
━━━━━━━━━━━━━━━━━━━━━
[Account]: @PokemonRestocks
[Content]: Prismatic Evolutions Box up at Sam's Club!
[Link]: https://x.com/PokemonRestocks/status/...

Detected: Feb 11, 9:00 AM
Source: Brave Search

📅 Reminders scheduled:
   • 24h before event
   • 30min before event
━━━━━━━━━━━━━━━━━━━━━
via pokemon-social-monitor
```

## Why Brave Search?

| Nitter (Old) | Brave Search (New) |
|--------------|-------------------|
| RSS feeds often down | API-backed reliability |
| No authentication needed | Structured results |
| Rate limited/blocked | Higher limits with API key |
| Limited search | Full search semantics |

## References

- **Brave Search API:** https://api.search.brave.com/docs
- **Date parsing patterns:** See `{baseDir}/references/date-parsing.md`
- **Scheduler logic:** See `{baseDir}/references/scheduler.md`