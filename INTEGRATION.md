# Session Health Monitor - Proper Integration

## The Right Way (Agent-Native)

**Don't use the Python script with cron.** Instead, integrate directly into your agent's workflow using OpenClaw tools.

### Add to HEARTBEAT.md

```markdown
## Session Health Check (Every Heartbeat)

**Run session_status to check token usage:**

1. Call `session_status` tool
2. Parse token count from output (format: "94816/200000")
3. Calculate percentage: `(current / 200000) * 100`
4. Check against thresholds:
   - **Discord:** 60%, 75%, 85%, 92.5%
   - **Standard:** 75%, 85%, 92.5%, 97.5%

**If threshold exceeded:**

### Warning Level (Discord 60%, Standard 75%)
- Summarize last 50 messages to `memory/YYYY-MM-DD.md`
- Commit: `git add memory/ && git commit -m "Session compression: warning" && git push`
- Route heavy tasks to sub-agents
- Alert: "Session at X% — light compression done"

### Critical Level (Discord 75%, Standard 85%)
- Summarize last 100 messages
- Force ALL tasks to sub-agents
- Commit and push
- Alert: "🔴 Session at X% — all tasks routed to sub-agents"

### Emergency Level (Discord 85%, Standard 92.5%)
- Block image uploads (Discord only)
- Minimal responses only
- Alert: "🚨 Session at X% — emergency mode, reset recommended"

### Lockdown Level (Discord 92.5%, Standard 97.5%)
- Refuse non-essential requests
- Force immediate reset
- Alert: "🔴 CRITICAL: Session at X% — RESET NOW"
```

## Example HEARTBEAT.md Entry

```markdown
## Token Monitor (Check First)

1. Run `session_status` tool
2. Extract token count from output
3. If > 120K (Discord) or > 150K (standard):
   - Compress last 50-100 messages to memory
   - Git commit + push
   - Route tasks to sub-agents
   - Alert Pro with percentage
4. If < threshold: HEARTBEAT_OK
```

## Why This Is Better

✅ **Uses native tools** (`session_status` tool, not shell commands)  
✅ **Runs in agent context** (has full session awareness)  
✅ **No external dependencies** (no Python, no cron)  
✅ **Channel-aware** (agent knows if it's Discord vs web)  
✅ **Integrated with existing heartbeat flow**

## Migration from Python Script

**Old way (broken):**
```bash
# Cron calls Python script
*/30 * * * * ~/scripts/token-monitor.py
```

**New way (works):**
```markdown
# Add to HEARTBEAT.md
## Session Health
Read session_status output, parse tokens, compress if needed
```

## Implementation

The agent should:
1. **Read HEARTBEAT.md** (already happens every heartbeat)
2. **Call session_status tool** (native OpenClaw tool)
3. **Parse output** (e.g., "Tokens: 94816/200000")
4. **Calculate percentage**
5. **Compare to thresholds**
6. **Take action** (compress, alert, route to sub-agents)

No external scripts needed!

---

**The Python script was a placeholder.** The real implementation is agent-native using OpenClaw's built-in tools.
