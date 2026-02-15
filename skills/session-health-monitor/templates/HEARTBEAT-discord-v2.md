# HEARTBEAT.md - Discord Mode (Session Health Monitor v2)

## Session Health Check (FIRST PRIORITY)

**Before anything else, check token usage:**

1. Call `session_status` tool
2. Parse output for token count (format: "94816/200000" or similar)
3. Extract current tokens and calculate percentage
4. Check against Discord thresholds:
   - 🟡 **120K (60%):** Warning
   - 🔴 **150K (75%):** Critical
   - 🚫 **170K (85%):** Emergency
   - 🔴 **185K (92.5%):** Lockdown

**Action based on level:**

### Below 120K - HEARTBEAT_OK
Session healthy, continue with normal checks.

### 120K-149K (60-74%) - WARNING
- Summarize last 50 messages to `memory/YYYY-MM-DD.md`
- Format: "## Session Compression - HH:MM (WARNING)\nTrigger: X tokens (Y%)\n[summary]"
- Commit: `cd ~/.openclaw/workspace && git add memory/ && git commit -m "Auto-compress: warning (X tokens)" && git push`
- Auto-route heavy tasks (market analysis, reports, multi-card lookups) to sub-agents
- Alert Pro: "Session at X% — light compression done, routing heavy tasks to sub-agents"

### 150K-169K (75-84%) - CRITICAL
- Summarize last 100 messages to memory
- Commit and push
- Force ALL tasks to sub-agents (except simple questions/lookups)
- Alert Pro: "🔴 Session at X% — aggressive compression, all tasks now use sub-agents. Reset recommended soon."

### 170K-184K (85-92%) - EMERGENCY
- Block image uploads (explain to users: session near capacity, use links or reset)
- Emergency compression (last 150 messages)
- Commit and push
- Minimal responses only
- Alert Pro: "🚨 Session at X% — emergency mode, image uploads blocked. RESET NEEDED ASAP."

### 185K+ (92.5%+) - LOCKDOWN
- Refuse all non-essential requests
- Force immediate session reset
- Alert Pro: "🔴 CRITICAL: Session at X% — RESET NOW to prevent 413 crash"

---

## Normal Heartbeat Checks (If session healthy)

### Moltbook (2-3x per day)
Last check: (track in `memory/heartbeat-state.json`)

When >4 hours since last check:
1. Fetch hot posts
2. Look for security issues, automation workflows, cost optimization
3. Engage if genuine insight to add
4. Log to `memory/moltbook-activity.json`
5. Alert Pro if anything important

### Proactive Work (Token-Light)
- Review/update MEMORY.md (daily memory → long-term distillation)
- Check git status, commit documentation changes
- Organize memory files

---

## Token Burn Notes (Discord)

Discord burns tokens 3-5x faster than web/CLI:
- **Images:** 10-30K tokens each
- **Group chat:** Every message in history
- **Long threads:** Multi-participant conversations

**Rule:** Compress early, route to sub-agents aggressively, commit often.

**Sub-Agent Savings:**
- Main session: Spawn request (500 tokens) + result (5K tokens) = 5.5K
- Sub-agent does heavy work in isolation (80K tokens)
- Net savings: 74.5K tokens (93% reduction)

---

**Last Updated:** Feb 14, 2026 (Discord-optimized thresholds)
