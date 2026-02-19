---
name: session-health-monitor
description: Prevents 413 context overflow errors through proactive token monitoring, compression, and sub-agent routing. Discord-optimized with aggressive thresholds. v3.0 adds dynamic context window detection.
metadata: { "openclaw": { "emoji": "💓" } }
---

# Session Health Monitor v3.0

**Prevents 413 context overflow errors** through proactive token monitoring, compression, and sub-agent routing.

**New in v3.0:**
✅ **Dynamic context window** - Adapts to actual model context (131K, 200K, 680K+)  
✅ **Percentage-based thresholds** - Works with any context size  
✅ **Idempotent compression** - Markers prevent re-compression  
✅ **Durable state separation** - Config/context never compressed  

## Problem

Sessions have varying context limits depending on the model:
- **Ollama models** (MiniMax, Kimi, DeepSeek): 131K tokens
- **Bankr models** (Sonnet, Haiku): 200K tokens
- **Bankr models** (Opus): 680K tokens

Hardcoded 200K thresholds don't work across all models. A 120K threshold on a 131K context = 91.6% usage — critical!

## Solution

**Percentage-based thresholds** that adapt to the actual model context window.

### Discord Mode (Aggressive)
- **60%:** Warning + light compression + auto-route heavy tasks
- **75%:** Critical compression + force all tasks to sub-agents
- **85%:** Emergency mode + block images
- **92.5%:** Lockdown mode

### Standard Mode (Web/CLI)
- **75%:** Warning
- **85%:** Critical compression + sub-agents
- **92.5%:** Emergency mode
- **97.5%:** Lockdown mode

## Features

✅ **Dynamic context detection** - Parses actual context from `openclaw sessions list`  
✅ **Percentage-based thresholds** - Works with any model context  
✅ **Auto-compression** to daily memory files  
✅ **Git auto-commit** after every compression  
✅ **Sub-agent routing** for heavy tasks (saves 70-90% tokens)  
✅ **Image blocking** at critical thresholds (Discord)  
✅ **Proactive monitoring** (30 min for Discord, 2 hours standard)  
✅ **OpenClaw cron integration** - Built-in usage telemetry (v2026.2.17+)

## How It Works

### 1. Dynamic Context Detection
The monitor now parses `openclaw sessions list` to get:
- Current session token count
- Actual context window for the current model

This means 75% threshold = 98K for 131K models, but 150K for 200K models.

### 2. Token Monitoring
Every heartbeat (or cron interval), the agent:
1. Parses `openclaw sessions list` for current token count and context
2. Calculates percentage based on actual context window
3. Compares against percentage-based thresholds
4. Triggers compression if needed

### 3. Compression (v2.0+ Idempotent)
When threshold hit:
1. **Checks for existing compression marker** for this level today
2. If already compressed at this level → skip (idempotent)
3. If not → summarizes recent messages (50-150 depending on severity)
4. **Adds compression marker** with timestamp and token count
5. **Appends to daily file** (preserves earlier compressions)
6. **Extracts important context to durable state** (config, decisions, tasks)
7. Commits and pushes to GitHub
8. Alerts user with appropriate message

### 4. Sub-Agent Routing
At elevated token levels:
- **Discord 60%+:** Auto-route heavy tasks (market analysis, reports, etc.)
- **Discord 75%+:** Force ALL tasks to sub-agents
- **Standard 75%+:** Auto-route heavy tasks
- **Standard 85%+:** Force ALL tasks to sub-agents

### 5. Image Blocking (Discord)
At 85%+ (Discord only):
- Block image uploads with explanation
- Offer alternatives: image links, sub-agent analysis, session reset

## Installation

### Quick Start (v3.0)

```bash
# 1. Ensure config uses percentages (v3.0+)
cat skills/session-health-monitor/config/channel-thresholds.json

# 2. Copy Discord template
cp skills/session-health-monitor/templates/HEARTBEAT-discord-v3.md HEARTBEAT.md

# 3. Create durable state file
cp skills/session-health-monitor/templates/durable-state-template.md memory/durable-state.md

# 4. Test the monitor
python3 skills/session-health-monitor/scripts/token-monitor.py
```

### OpenClaw Cron (Recommended - v2026.2.17+)

**Option 1: Using OpenClaw Cron (includes telemetry)**

```bash
# Add OpenClaw cron job - runs every 30 minutes for Discord
openclaw cron add --schedule "*/30 * * * *" --session-target isolated --payload '{"kind":"agentTurn","message":"Run session-health-monitor to check token levels and compress if needed. Report status."}' --delivery '{"mode":"announce"}'

# Or for standard (web/CLI): every 2 hours
openclaw cron add --schedule "0 */2 * * *" --session-target isolated --payload '{"kind":"agentTurn","message":"Run session-health-monitor to check token levels and compress if needed. Report status."}' --delivery '{"mode":"announce"}'
```

Benefits of OpenClaw cron:
- ✅ Built-in usage telemetry (tracks tokens per job)
- ✅ No system crontab needed
- ✅ Automatic job management
- ✅ Delivers results directly to chat

### System Crontab (Legacy)

```bash
# Add to crontab
crontab -e

# Discord: check every 30 minutes
*/30 * * * * /home/profeeder/.openclaw/workspace/skills/session-health-monitor/scripts/token-monitor.py

# Or for standard (web/CLI): every 2 hours
0 */2 * * * /home/profeeder/.openclaw/workspace/skills/session-health-monitor/scripts/token-monitor.py
```

## Configuration

### channel-thresholds.json (v3.0 Format)

```json
{
  "discord": {
    "warning_pct": 0.60,
    "critical_pct": 0.75,
    "emergency_pct": 0.85,
    "lockdown_pct": 0.925,
    "heartbeat_interval_minutes": 30,
    "compression_depth": 100,
    "block_images_at": 0.85,
    "auto_subagent_at": 0.60,
    "force_subagent_at": 0.75
  },
  "default": {
    "warning_pct": 0.75,
    "critical_pct": 0.85,
    "emergency_pct": 0.925,
    "lockdown_pct": 0.975,
    "heartbeat_interval_minutes": 120,
    "compression_depth": 50,
    "block_images_at": null,
    "auto_subagent_at": 0.75,
    "force_subagent_at": 0.85
  }
}
```

### Key Differences: v2.0 vs v3.0

| Feature | v2.0 | v3.0 |
|---------|------|------|
| Context window | Hardcoded 200K | Dynamic (131K-680K) |
| Thresholds | Absolute tokens | Percentages |
| Discord warning | 120K | 60% |
| Discord critical | 150K | 75% |
| Works with Ollama | ❌ | ✅ |

## Files

```
session-health-monitor/
├── SKILL.md (this file)
├── config/
│   └── channel-thresholds.json (percentage-based thresholds)
├── scripts/
│   └── token-monitor.py (dynamic context detection)
├── templates/
│   ├── HEARTBEAT-discord-v3.md (v3.0 aggressive mode)
│   ├── HEARTBEAT-discord-v2.md (v2.0 legacy)
│   └── HEARTBEAT-standard.md (normal mode)
└── data/
    └── monitor-state.json (runtime state)
```

## Testing

```bash
# Test with actual context detection
python3 skills/session-health-monitor/scripts/token-monitor.py

# Expected output:
# Found main session: 23k/131k (17%)
# 📊 Session: 23,000/131,000 tokens (17.6%)
# ✅ Session healthy: 23,000/131,000 tokens (17.6%)

# Check state
cat skills/session-health-monitor/data/monitor-state.json

# View compression history
cat memory/$(date +%Y-%m-%d).md
```

## Troubleshooting

**Q: Shows wrong context window?**
- Check: `openclaw sessions list` - ensure main session is listed
- Script parses "agent:main:main" line specifically

**Q: Compression triggers too early/late?**
- Adjust percentage thresholds in `config/channel-thresholds.json`
- Remember: 75% of 131K = 98K, but 75% of 200K = 150K

**Q: Old v2.0 config causing issues?**
- Delete old config and regenerate from v3.0 format
- Use percentages (0.60) not absolute values (120000)

## Credits

Built by Koda (Feb 2026) for Pro to solve context window mismatch issues.

## License

MIT - Free to use, modify, and share.
