# HEARTBEAT.md - Standard Mode

## Session Health Check (Every Heartbeat)

**FIRST PRIORITY:** Check token usage to prevent session overflow.

### Token Monitoring

1. Check current token count via `session_status`
2. **At 150K tokens (75% - WARNING):**
   - 🟡 Alert user about token usage
   - Recommend compression if planning large workflows
   - Suggest sub-agents for heavy tasks
   - Continue normal operation
   
3. **At 170K tokens (85% - CRITICAL):**
   - 🔴 Auto-compress (last 50 messages → memory)
   - Force heavy tasks to sub-agents
   - Alert user to reset soon
   - Commit to GitHub
   
4. **At 185K tokens (92.5% - EMERGENCY):**
   - 🚫 Emergency compression
   - Block all heavy operations
   - Alert user: reset ASAP
   
5. **At 195K tokens (97.5% - LOCKDOWN):**
   - 🔴 CRITICAL: Minimal responses only
   - Reject non-essential requests
   - Force reset

### Sub-Agent Routing (Standard)

**Auto-route to sub-agents at 150K+ for:**
- Multi-step workflows
- Report generation
- Data analysis tasks
- Web scraping

**Force ALL tasks to sub-agents at 170K+**

### Compression Workflow

```python
# 1. Summarize messages to memory file
today = datetime.now().strftime("%Y-%m-%d")
memory_path = f"memory/{today}.md"

# 2. Write compression note
with open(memory_path, "a") as f:
    f.write(f"\n## Compression {timestamp} ({level})\n")
    f.write(summary)

# 3. Commit to GitHub
git add memory/
git commit -m "Auto-compress: {level} ({tokens} tokens)"
git push
```

### Alert Messages

**150K (75% - Warning):**
```
🟡 **Session Health Notice**

Your session is at 75% capacity (150K/200K tokens).

**Status:** Everything still works normally.

**Recommendations:**
- If planning large workflow, let me know — I'll use a sub-agent
- Consider resetting session at next natural stopping point

**What I'm doing:**
- Monitoring token usage every 2 hours
- Ready to compress at 85% if needed

Your work auto-saves to GitHub — nothing will be lost.
```

**170K (85% - Critical):**
```
🔴 **Session Health Critical**

Your session is at 85% capacity (170K/200K tokens).

**What I just did:**
✅ Compressed recent work to `memory/YYYY-MM-DD.md`
✅ Committed to GitHub
✅ Routing heavy tasks to sub-agents

**Please reset this session soon** to avoid 413 errors.

Type `/reset` or start fresh when convenient.
```

**185K (92.5% - Emergency):**
```
🚫 **Session Emergency**

Your session is at 92.5% capacity (185K/200K tokens).

**IMMEDIATE ACTION REQUIRED:**
Reset this session NOW to prevent crashes.

All work is backed up to GitHub.

Type `/reset` or start a new chat immediately.
```

### Rule
**Proactive compression beats emergency resets.** Check tokens every 2 hours, compress early, commit often.
