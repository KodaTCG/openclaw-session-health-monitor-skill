# Pokemon TCG Suite - Implementation Roadmap

**Started:** 2026-02-11 22:19 PST  
**Goal:** Complete suite ready by morning

---

## ✅ COMPLETED (Before Bed)

### 1. Market Reports
- [x] Daily reports at 8 AM
- [x] Weekly reports at Sunday 9 AM
- [x] One unified Discord webhook
- [x] Clickable card links to TCGdex
- [x] Real TCGdex API data

### 2. Security Fixes
- [x] Removed ALL hardcoded webhooks
- [x] All scripts use env-only config
- [x] Security audit completed

---

## 🔧 IN PROGRESS (While You Sleep)

### 3. On-Demand Discord Analysis
**Goal:** User types "/price Charizard" in Discord → I respond with analysis

**Implementation:**
- [ ] Create Discord command parser
- [ ] Connect to existing market_analytics.py
- [ ] Format response for Discord chat

### 4. Restock Monitor (Enhanced)
**Goal:** Smart frequency based on restock windows

**Schedule:**
| Retailer | Window | Check Frequency |
|----------|--------|-----------------|
| Target | 7-11 AM ET weekdays | Every 60 sec |
| Walmart | Random (often ~9 PM ET) | Every 2 min |
| Pokemon Center | 9-10 AM PT weekdays | Every 60 sec |
| Outside windows | - | Every 10 min |

**Implementation:**
- [ ] Fix auto-intensity logic
- [ ] Add restock detection patterns
- [ ] Queue detection integration
- [ ] Discord alerts with opt-in mentions

### 5. Twitter/X Monitor
**Goal:** Monitor @PokemonRestocks and @PokeTCGAlerts

**Options:**
- Nitter (free, but unreliable)
- X API (paid)
- RSS feeds (if available)
- Web scraping (Brave Search fallback)

**Implementation:**
- [ ] Set up Nitter alternative
- [ ] Parse tweet content
- [ ] Send to Discord

### 6. Opt-In Notification System
**Goal:** Users can opt into @mentions for restock alerts

**Commands in Discord:**
- "opt in restocks" → Added to mention list
- "opt out restocks" → Removed from list
- "my alerts" → Show current settings

**Implementation:**
- [ ] User preference storage
- [ ] Mention building logic
- [ ] Integration with all alert types

---

## 📋 DELIVERABLES BY MORNING

1. **Working Discord commands** for price checks
2. **Smart restock monitor** running on cron
3. **Twitter monitor** posting new tweets to Discord
4. **Opt-in system** for notifications
5. **Complete documentation** for all tools

---

## 🛠️ TECHNICAL NOTES

### Environment Variables Required
```bash
DISCORD_WEBHOOK_URL=https://discord.com/api/webhooks/...
BRAVE_API_KEY=xxx
# (Add any Twitter/Nitter credentials if needed)
```

### Cron Jobs to Set Up
```cron
# Market reports
0 8 * * *     [env] && python3 market_analytics.py
0 9 * * 0     [env] && python3 market_analytics.py --weekly

# Restock monitoring (every 2 min during windows)
*/2 * * * *   [env] && python3 restock_monitor.py --single-check

# Twitter monitoring (every 5 min)
*/5 * * * *   [env] && python3 social_monitor.py --check-now
```

---

**Status:** Building... 🏗️
