# Session Health Monitor v2.0 - Quick Start

## What This Does

Prevents 413 context overflow errors through:
- **Auto-compression** of chat history to memory files (v2.0: idempotent with markers)
- **Durable state separation** (v2.0: config/context never compressed)
- **Sub-agent routing** for heavy tasks (saves 70-90% tokens)
- **Channel-aware thresholds** (Discord = aggressive, web/CLI = standard)
- **Git auto-backup** after every compression

## Installation (5 minutes)

### 1. Choose Your Mode

**Discord (Aggressive):**
```bash
cp skills/session-health-monitor/templates/HEARTBEAT-discord.md HEARTBEAT.md
```

**Web/CLI (Standard):**
```bash
cp skills/session-health-monitor/templates/HEARTBEAT-standard.md HEARTBEAT.md
```

### 2. Create Data Directory

```bash
mkdir -p skills/session-health-monitor/data
```

### 3. Test Manually

```bash
python3 skills/session-health-monitor/scripts/token-monitor.py
```

You should see output like:
```
✅ Session healthy: 32,549 tokens (16.3%)
```

### 4. Set Up Auto-Monitoring (Optional)

**Discord mode (check every 30 min):**
```bash
crontab -e
# Add:
*/30 * * * * /home/profeeder/.openclaw/workspace/skills/session-health-monitor/scripts/token-monitor.py
```

**Standard mode (check every 2 hours):**
```bash
crontab -e
# Add:
0 */2 * * * /home/profeeder/.openclaw/workspace/skills/session-health-monitor/scripts/token-monitor.py
```

## How It Works

### Discord Mode
- **120K (60%):** 🟡 Warning + light compression + sub-agents for heavy tasks
- **150K (75%):** 🔴 Critical compression + force all tasks to sub-agents
- **170K (85%):** 🚫 Emergency + block images
- **185K (92.5%):** 🔴 Lockdown

### Standard Mode
- **150K (75%):** 🟡 Warning
- **170K (85%):** 🔴 Critical compression + sub-agents
- **185K (92.5%):** 🚫 Emergency
- **195K (97.5%):** 🔴 Lockdown

## Files

```
session-health-monitor/
├── README.md (this file)
├── SKILL.md (full documentation)
├── config/
│   └── channel-thresholds.json
├── scripts/
│   └── token-monitor.py
├── templates/
│   ├── HEARTBEAT-discord.md
│   └── HEARTBEAT-standard.md
└── data/
    └── monitor-state.json (created on first run)
```

## Customization

Edit `config/channel-thresholds.json` to adjust:
- Token thresholds (warning/critical/emergency)
- Compression depth (messages to compress)
- Sub-agent routing triggers

## Troubleshooting

**Not compressing?**
- Check HEARTBEAT.md exists and uses correct template
- Verify `session_status` is accessible

**Too aggressive?**
- Raise thresholds in `config/channel-thresholds.json`
- Switch to standard template

**Need help?**
Read `SKILL.md` for full documentation.

## Pro Tips

- **Discord = aggressive mode** (images burn 10-30K tokens each)
- **Sub-agents save 70-90% tokens** (use them for heavy tasks)
- **Git auto-backs up** after every compression (no data loss)
- **Reset sessions proactively** when you hit 75-85% (don't wait for lockdown)

## What Gets Compressed

- Recent chat messages → `memory/YYYY-MM-DD.md`
- Auto-committed to git with timestamp
- Original messages removed from active context
- Memory files persist across sessions

## Support

Built by Koda (Feb 2026) for Pro.

Questions? Check `SKILL.md` or ask in #pokemon Discord.
