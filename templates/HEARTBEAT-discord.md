# HEARTBEAT.md - Discord Aggressive Mode

## Session Health Check (Every Heartbeat - Discord)

**FIRST PRIORITY:** Check token usage to prevent session overflow.

**Discord Mode:** Aggressive compression enabled (tokens burn 3-5x faster due to images + group chat)

### Token Monitoring

1. Check current token count via `session_status`
2. **At 120K tokens (60% - WARNING):**
   - 🟡 Alert user about token usage
   - Light compression (last 50 messages → memory)
   - Auto-route heavy tasks to sub-agents
   - Commit to GitHub
   
3. **At 150K tokens (75% - CRITICAL):**
   - 🔴 Aggressive compression (last 100 messages → memory)
   - Force ALL tasks to sub-agents
   - Alert user to consider reset
   - Commit to GitHub
   
4. **At 170K tokens (85% - EMERGENCY):**
   - 🚫 Block image uploads (10-30K tokens each)
   - Emergency compression
   - Lock down heavy operations
   - Alert user: reset ASAP
   
5. **At 185K tokens (92.5% - LOCKDOWN):**
   - 🔴 CRITICAL: Force minimal responses only
   - Reject all non-essential requests
   - Emergency alert to reset NOW

### Sub-Agent Routing (Discord)

**Auto-route to sub-agents at 120K+ for:**
- Market analysis
- Multi-card lookups (>3 cards)
- Report generation
- Web scraping workflows
- Bulk data operations

**Force ALL tasks to sub-agents at 150K+**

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

**120K (60% - Warning):**
```
🟡 **Discord Session Health**

This Discord chat is at 60% capacity (120K/200K tokens).

**Discord burns tokens faster** due to images and group chat history.

**What I'm doing:**
✅ Light compression → memory files
✅ Auto-routing heavy tasks to sub-agents
✅ Monitoring every 30 minutes

**Tips:**
- Share image links instead of uploads when possible
- Let me handle big tasks via sub-agents (more efficient)

Your work auto-saves to GitHub every compression.
```

**150K (75% - Critical):**
```
🔴 **Discord Session Critical**

This chat is at 75% capacity (150K/200K tokens).

**What I just did:**
✅ Aggressive compression (last 100 messages → memory)
✅ Committed to GitHub
✅ **All tasks now route to sub-agents automatically**

**Restrictions:**
- Heavy workflows → sub-agent only
- Image uploads discouraged (will warn)

**Please reset this Discord chat soon** to keep things running smoothly.
```

**170K (85% - Emergency):**
```
🚫 **Discord Session Emergency**

This chat is at 85% capacity (170K/200K tokens).

**RESTRICTIONS NOW ACTIVE:**
❌ Image uploads BLOCKED (token overflow risk)
❌ Long outputs summarized only
❌ Multi-step workflows → sub-agent only

**You MUST reset this session soon** to prevent crashes (413 errors).

Type `/reset` or start a new chat when convenient.
All work is backed up to GitHub — nothing will be lost.
```

### Rule
**Proactive compression beats emergency resets.** Check tokens every 30 min, compress early, commit often.
