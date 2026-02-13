---
name: pokemon-restock-monitor
description: Auto-restock detection for Walmart, Target, and Pokémon Center. Automatically switches intensity based on restock windows. Sends Discord alerts via webhook. Runs 24/7 via cron.
metadata: { "openclaw": { "emoji": "🎴" } }
---

# Pokémon TCG Restock Monitor

Auto-detects and alerts on Pokemon TCG product restocks.

## Auto-Intensity Mode

The monitor **automatically adjusts intensity** based on restock windows:

| Intensity | Interval | When |
|-----------|----------|------|
| 🔥 HIGH | 30 sec | During Walmart/Target restock windows |
| ⚡ MEDIUM | 60 sec | Pokemon Center restock window |
| 💤 NORMAL | 5 min | Outside all restock windows |

## Restock Windows (Pacific Time)

| Retailer | Days | Time | Intensity |
|----------|------|------|-----------|
| **Walmart** | Tue-Fri | 7-10 AM | 🔥 HIGH (30s) |
| **Target** | Mon/Wed/Fri | 8-11 AM | 🔥 HIGH (30s) |
| **Pokemon Center** | Weekdays | 10AM-3PM ET | ⚡ MEDIUM (60s) |

## Quick Start

```bash
# Start auto monitor (runs continuously)
python3 scripts/start_monitor.sh

# Single check
python3 scripts/auto_monitor.py --single-check

# Check schedule
python3 scripts/auto_monitor.py --schedule
```

## Scripts

```
pokemon-restock-monitor/scripts/
├── auto_monitor.py      # Main auto-intensity monitor
├── restock_monitor.py   # High-intensity mode script
├── monitor.py           # Manual alerts
└── start_monitor.sh     # Startup script
```

## Auto-Monitor Features

- ✅ Auto-switches HIGH/NORMAL based on restock windows
- ✅ Discord alerts only when restocks found
- ✅ Intensity change notifications sent to Discord
- ✅ Runs 24/7 via cron

## Cron Jobs (Active)

The system runs via OpenClaw cron:

```
restock-auto-monitor  Every 2 min  → auto_monitor.py single check
queue-detector        Every 2 min  → Check for actual waiting rooms
social-monitor        Every 5 min  → Twitter/X restock announcements
```

## Usage

```bash
# Manual single check
python3 scripts/auto_monitor.py --single-check

# Run high intensity mode
python3 scripts/restock_monitor.py --high-intensity

# Test Discord
python3 scripts/monitor.py --test
```

## Integration

- **pokemon-queue-detector**: Alert if queues found
- **pokemon-social-monitor**: Alert if restock tweets found
- **pokemon-discord-notifier**: Sends formatted Discord notifications

## Discord Alerts

Restock alerts are sent with:
- Retailer (Walmart/Target/Pokemon Center)
- Product link
- Intensity level
- Timestamp

## Environment

```bash
DISCORD_WEBHOOK_URL=https://discord.com/api/webhooks/...
# Auto-configured from OpenClaw environment
```