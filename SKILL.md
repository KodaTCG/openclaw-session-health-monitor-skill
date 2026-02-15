---
name: session-health-monitor
description: Prevents 413 context overflow errors through proactive token monitoring, compression, and sub-agent routing. Discord-optimized with aggressive thresholds. Auto-compresses sessions and routes heavy tasks to sub-agents.
metadata: { "openclaw": { "emoji": "💓" } }
---

# Session Health Monitor

**Prevents 413 context overflow errors** through proactive token monitoring, compression, and sub-agent routing.

## Problem

Sessions have a 200K token limit. When exceeded, the session breaks with 413 errors. This is especially problematic in Discord due to:
- Image uploads (10-30K tokens each)
- Group chat history
- Long multi-participant conversations

## Solution

**Channel-aware compression system** with aggressive thresholds for Discord, standard for web/CLI.

### Discord Mode (Aggressive)
- **120K (60%):** Warning + light compression + auto-route heavy tasks
- **150K (75%):** Critical compression + force all tasks to sub-agents
- **170K (85%):** Emergency mode + block images
- **185K (92.5%):** Lockdown mode

### Standard Mode (Web/CLI)
- **150K (75%):** Warning
- **170K (85%):** Critical compression + sub-agents
- **185K (92.5%):** Emergency mode
- **195K (97.5%):** Lockdown mode

## Features

✅ **Auto-compression** to daily memory files  
✅ **Git auto-commit** after every compression  
✅ **Sub-agent routing** for heavy tasks (saves 70-90% tokens)  
✅ **Image blocking** at critical thresholds (Discord)  
✅ **Channel-specific thresholds** (Discord vs web/CLI)  
✅ **Proactive monitoring** (30 min for Discord, 2 hours standard)

## Installation

### 1. Copy Templates

```bash
# Use Discord template for Discord sessions
cp skills/session-health-monitor/templates/HEARTBEAT-discord.md HEARTBEAT.md

# Or use standard template for web/CLI
cp skills/session-health-monitor/templates/HEARTBEAT-standard.md HEARTBEAT.md
```

### 2. Set Up Monitoring Cron

```bash
# Add to crontab
crontab -e

# Discord: check every 30 minutes
*/30 * * * * /home/profeeder/.openclaw/workspace/skills/session-health-monitor/scripts/token-monitor.py

# Or for standard (web/CLI): every 2 hours
0 */2 * * * /home/profeeder/.openclaw/workspace/skills/session-health-monitor/scripts/token-monitor.py
```

### 3. Initialize Data Directory

```bash
mkdir -p skills/session-health-monitor/data
```

## How It Works

### 1. Token Monitoring
Every heartbeat (or cron interval), the agent:
1. Checks `session_status` for current token count
2. Compares against channel-specific thresholds
3. Triggers compression if needed

### 2. Compression
When threshold hit:
1. Summarizes recent messages (50-100 depending on severity)
2. Writes to `memory/YYYY-MM-DD.md`
3. Commits and pushes to GitHub
4. Alerts user with appropriate message

### 3. Sub-Agent Routing
At elevated token levels:
- **Discord 120K+:** Auto-route heavy tasks (market analysis, reports, etc.)
- **Discord 150K+:** Force ALL tasks to sub-agents
- **Standard 150K+:** Auto-route heavy tasks
- **Standard 170K+:** Force ALL tasks to sub-agents

**Why sub-agents save tokens:**
- Main session only sees spawn request (~500 tokens) + result (~5K tokens)
- Sub-agent does heavy work in isolation (~80K tokens)
- Net savings: ~75K tokens (93% reduction)

### 4. Image Blocking (Discord)
At 170K tokens (Discord only):
- Block image uploads with explanation
- Offer alternatives: image links, sub-agent analysis, session reset

## Files

```
session-health-monitor/
├── SKILL.md (this file)
├── config/
│   └── channel-thresholds.json (Discord vs default thresholds)
├── scripts/
│   └── token-monitor.py (main monitoring script)
├── templates/
│   ├── HEARTBEAT-discord.md (aggressive mode)
│   └── HEARTBEAT-standard.md (normal mode)
└── data/
    └── monitor-state.json (runtime state)
```

## Configuration

Edit `config/channel-thresholds.json` to adjust:
- Warning/critical/emergency thresholds
- Compression depth (messages to compress)
- Heartbeat interval
- Image blocking threshold
- Sub-agent routing triggers

## User Education

Add to your server/workspace welcome:

**Discord:**
> 🐻 **Koda - Discord Session Tips**
> 
> Discord burns tokens 3-5x faster than other platforms due to images and group chat.
> 
> **Auto-protections enabled:**
> ✅ Aggressive compression at 60% capacity
> ✅ Auto-route heavy tasks to sub-agents
> ✅ Block images at 85% (prevents crashes)
> 
> **You can help:**
> - Share image links instead of uploads
> - Reset chat periodically (I auto-backup to GitHub)
> - Let me handle big tasks via sub-agents
> 
> **You won't lose work** — everything saves to memory + GitHub.

## Testing

```bash
# Test compression manually
python3 skills/session-health-monitor/scripts/token-monitor.py

# Check state
cat skills/session-health-monitor/data/monitor-state.json

# View compression history
cat memory/$(date +%Y-%m-%d).md
```

## Maintenance

- **Daily memory files:** Auto-created in `memory/YYYY-MM-DD.md`
- **Git commits:** Auto-pushed after each compression
- **State file:** Updated every check with current token count
- **Old memory files:** Keep or archive as needed (auto-backed to GitHub)

## Troubleshooting

**Q: Agent not compressing even at threshold?**
- Check cron is running: `crontab -l`
- Verify HEARTBEAT.md exists and is correct template
- Check `data/monitor-state.json` for last check time

**Q: Too aggressive for my use case?**
- Edit `config/channel-thresholds.json` to raise thresholds
- Switch to standard template instead of Discord template

**Q: Sub-agents not triggering?**
- Verify agent has `sessions_spawn` capability
- Check task matches routing keywords in HEARTBEAT.md

## Future Enhancements

- [ ] Auto-detect channel type (no manual template selection)
- [ ] Configurable compression strategies (summary vs deletion)
- [ ] Multi-session health dashboard
- [ ] Predictive token usage alerts
- [ ] Integration with OpenClaw core (make default behavior)

## Credits

Built by Koda (Feb 2026) for Pro to solve Discord 413 overflow issues.

## License

MIT - Free to use, modify, and share.
