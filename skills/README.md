# 🎴 Pokemon TCG Collector Suite

**Complete automated toolset for Pokemon TCG collectors.**

Monitors restocks, analyzes prices, tracks Twitter alerts, and notifies you via Discord.

---

## ✨ Features

| Feature | Status | Description |
|---------|--------|-------------|
| **Daily Market Reports** | ✅ Active | Sends daily price analysis at 8 AM |
| **Weekly Reports** | ✅ Active | Sunday 9 AM comprehensive analysis |
| **Smart Restock Monitor** | ✅ Active | Checks Target/Walmart/PokemonCenter every 2 min |
| **Queue Detection** | ✅ Active | Detects waiting rooms during high traffic |
| **Twitter/X Monitor** | ✅ Active | Tracks @PokemonRestocks & @PokeTCGAlerts every 5 min |
| **On-Demand Price Checks** | ✅ Ready | Ask in Discord: "price check Charizard" |
| **Opt-In Notifications** | ✅ Ready | Get @mentioned for restock alerts |

---

## 🚀 Quick Start

Everything is already running! Cron jobs were installed automatically.

### Environment Variables (Already Set)
```bash
# These are in your crontab already:
DISCORD_WEBHOOK_URL=https://discord.com/api/webhooks/1471086722535264492/...
BRAVE_API_KEY=BSAAscPQz-qYlDNieaL70a7zaVl_aYT
```

### What's Running

| Service | Frequency | Schedule |
|---------|-----------|----------|
| Daily Market Report | Daily | 8:00 AM |
| Weekly Market Report | Sundays | 9:00 AM |
| Restock Monitor | Every 2 min | 24/7 (intelligent frequency) |
| Twitter Monitor | Every 5 min | 24/7 |
| Queue Detector | Every 3 min | 24/7 |

---

## 📊 Market Reports

### Daily Report (8 AM)
- Analyzes your watchlist cards
- Shows TCGPlayer USD + CardMarket EUR prices
- Calculates trading signals (BUY/HOLD/SELL)
- Clickable card links to TCGdex

**Watchlist** (edit in `pokemon-market-report/scripts/market_analytics.py`):
- Cynthia's Garchomp ex
- Team Rocket's Mewtwo ex
- Charizard VMAX
- Miraidon ex
- Iron Valiant ex
- Pikachu ex
- Mew ex

### Weekly Report (Sunday 9 AM)
Same format but includes trending analysis.

---

## 🔔 Smart Restock Monitor

Automatically adjusts check frequency based on known restock windows:

### Target
- **Window:** Weekdays 7-11 AM ET
- **Check Frequency:** Every 60 seconds during window
- **Check Frequency:** Every 10 min outside window

### Walmart
- **Window:** Daily 8-11 PM ET (plus random drops)
- **Check Frequency:** Every 2 min during window
- **Check Frequency:** Every 15 min outside window

### Pokémon Center
- **Window:** Weekdays 9-11 AM PT and 12-3 PM PT
- **Check Frequency:** Every 60 seconds during window
- **Check Frequency:** Every 10 min outside window

---

## 👤 Opt-In Notification System

Get @mentioned in Discord when restocks happen!

### Commands (in Discord)

| Command | Action |
|---------|--------|
| `opt in restocks` | Get @mentioned for restock alerts |
| `opt in social` | Get @mentioned for Twitter alerts |
| `opt in all` | Get @mentioned for everything |
| `opt out restocks` | Stop restock mentions |
| `opt out all` | Stop all mentions |
| `my alerts` | Show your current settings |

### How It Works
When a restock is detected, the bot will:
1. Send alert to Discord channel
2. @mention opted-in users/roles in the message
3. Include product link and details

---

## 🐦 Twitter Monitor

Monitors:
- **@PokemonRestocks** - Community restock tracker
- **@PokeTCGAlerts** - TCG-specific alerts

Uses **Nitter RSS** (free, no API needed) with Brave Search fallback.

### Alert Priority
- 🔥 **URGENT**: Contains "in stock", "available now", "restock"
- ⚡ **HIGH**: Contains "tomorrow", "dropping soon", etc.
- 📢 **MEDIUM**: General announcements
- 💬 **LOW**: Other tweets (not sent to Discord)

---

## 🚶 Queue Detector

Detects when retailers activate waiting rooms or queues:
- Monitors known queue URLs
- Detects rate limiting (429 errors)
- Sends alert if you're in a queue
- Helps you know when to try checking out

---

## 💬 On-Demand Commands

In Discord, you can ask:

| Query | Response |
|-------|----------|
| `price Charizard VMAX` | Current market price analysis |
| `check restocks` | Manual restock check |
| `market report` | Run daily report now |
| `status` | Show monitor status |

---

## 📁 File Structure

```
skills/
├── pokemon-market-report/           # ✅ Market analysis
│   └── scripts/market_analytics.py
│
├── pokemon-restock-monitor/         # ✅ Restock detection
│   └── scripts/smart_restock_monitor.py
│
├── pokemon-queue-detector/          # ✅ Queue detection
│   └── scripts/queue_detector.py
│
├── pokemon-social-monitor/          # ✅ Twitter/X monitoring
│   └── scripts/twitter_monitor.py
│
├── pokemon-discord-notifier/        # ✅ Notification management
│   └── scripts/notification_manager.py
│
├── setup-all-crons.sh               # ✅ Master setup script
└── README.md                         # This file
```

---

## 🔍 Monitoring & Logs

### View Real-Time Logs
```bash
# Watch restock monitor in real-time
tail -f /tmp/pokemon_restock.log

# Check twitter monitor
tail -f /tmp/pokemon_twitter.log

# Check queue detector
tail -f /tmp/pokemon_queue.log

# Check market reports
tail -f /tmp/pokemon_daily_report.log
```

### Check Cron Jobs
```bash
crontab -l | grep pokemon
```

### Manual Test
```bash
# Test restock monitor
export DISCORD_WEBHOOK_URL="..."
export BRAVE_API_KEY="..."
cd /home/profeeder/.openclaw/workspace/skills/pokemon-restock-monitor/scripts
python3 smart_restock_monitor.py --check

# Test Twitter monitor
cd /home/profeeder/.openclaw/workspace/skills/pokemon-social-monitor/scripts
python3 twitter_monitor.py --check

# Test queue detector
cd /home/profeeder/.openclaw/workspace/skills/pokemon-queue-detector/scripts
python3 queue_detector.py --retailer target
```

---

## ⚙️ Customization

### Edit Watchlist
Edit `pokemon-market-report/scripts/market_analytics.py`:
```python
WATCHLIST = [
    ("Card Name", "Set Name"),
    ("Miraidon ex", ""),  # Empty = any set
]
```

### Add Retailers
Edit `pokemon-restock-monitor/scripts/smart_restock_monitor.py` and add to `RESTOCK_WINDOWS`.

### Change Notification Preferences
```bash
cd /home/profeeder/.openclaw/workspace/skills/pokemon-discord-notifier/scripts
python3 notification_manager.py --add-user @YourDiscordHandle
```

---

## 🔒 Security

- ✅ **No hardcoded secrets** - All use environment variables
- ✅ **Webhook secured** - Only uses `DISCORD_WEBHOOK_URL` env var
- ✅ **API keys protected** - Brave API key from env only

---

## 🆘 Troubleshooting

### Discord alerts not sending
1. Check webhook URL is set: `echo $DISCORD_WEBHOOK_URL`
2. Test manually: `python3 smart_restock_monitor.py --test-discord`
3. Check log: `tail /tmp/pokemon_restock.log`

### Twitter monitor not finding tweets
- Nitter instances can be unreliable
- Uses Brave Search as automatic fallback
- Check log: `tail /tmp/pokemon_twitter.log`

### Too many/few alerts
- Edit check intervals in respective scripts
- Adjust keyword sensitivity
- Modify `RESTOCK_WINDOWS` for different times

### IP getting rate limited
- Monitor already adjusts frequency intelligently
- Check intervals are conservative by default
- Add delays if needed in scripts

---

## 📊 Expected Alerts

Based on your watchlist, you should receive:

| Alert Type | Expected Frequency |
|------------|-------------------|
| Daily Market Report | Daily at 8 AM |
| Weekly Market Report | Sundays at 9 AM |
| Restock Alerts | 0-3 per week (varies by availability) |
| Twitter Alerts | 1-10 per day (during active periods) |
| Queue Alerts | Only during high traffic drops |

---

## 🎯 Success Metrics

You'll know it's working when:
- ✅ 8 AM daily report appears in Discord
- ✅ Restock alerts include your @mention (if opted in)
- ✅ Twitter restock announcements post to Discord within 5-10 min
- ✅ You can ask "price check [card]" and get a response

---

**Built with ❤️ for Pokemon TCG collectors**

*Suite version: 2.0 | Last updated: 2026-02-11*
