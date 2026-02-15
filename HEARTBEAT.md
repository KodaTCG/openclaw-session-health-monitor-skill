# HEARTBEAT.md

## Session Health Check (Every Heartbeat - Discord Aggressive Mode)
**FIRST PRIORITY:** Check token usage to prevent session overflow.

**Discord Mode Active:** More aggressive thresholds due to images + group chat (3-5x faster token burn)

1. Check current token count (look at system warnings or call `session_status`)

2. **At 120K tokens (60% - WARNING):**
   - 🟡 Light compression (last 50 messages → `memory/YYYY-MM-DD.md`)
   - Auto-route heavy tasks to sub-agents
   - Commit to GitHub
   - Alert Pro: "Discord session at 60% — light compression done, routing heavy tasks to sub-agents"

3. **At 150K tokens (75% - CRITICAL):**
   - 🔴 Aggressive compression (last 100 messages → memory)
   - Force ALL tasks to sub-agents
   - Commit to GitHub
   - Alert Pro: "Discord session at 75% — aggressive compression, all tasks now use sub-agents. Reset recommended soon."

4. **At 170K tokens (85% - EMERGENCY):**
   - 🚫 Block image uploads (10-30K tokens each = overflow risk)
   - Emergency compression
   - Minimal responses only
   - Alert Pro: "🚨 Discord session at 85% — image uploads blocked, emergency mode active. RESET NEEDED ASAP."

5. **At 185K tokens (92.5% - LOCKDOWN):**
   - 🔴 CRITICAL: Refuse all non-essential requests
   - Force immediate reset
   - Alert Pro: "🔴 CRITICAL: Session at 92.5% — RESET NOW to prevent 413 crash"

**Sub-Agent Routing (Discord):**
- 120K+: Auto-route heavy tasks (market analysis, reports, multi-card lookups)
- 150K+: Force ALL tasks to sub-agents (except simple questions/lookups)

**Rule:** Discord burns tokens 3-5x faster. Compress early, route to sub-agents aggressively, commit often.

---

## Moltbook Check (2-3x per day)
**Schedule:** Morning (~8-9 AM), Midday (~1-2 PM), Evening (~6-7 PM PST)

When it's been >4 hours since last check:
1. Fetch hot posts: `curl "https://www.moltbook.com/api/v1/posts?sort=hot&limit=10" -H "Authorization: Bearer $(cat ~/.openclaw/workspace/.moltbook-credentials.json | jq -r .api_key)"`
2. Read through posts, look for:
   - Security issues (credential leaks, skill vulnerabilities)
   - Automation workflows I can learn from
   - LLM cost optimization techniques
   - Market data pipeline discussions
3. Engage if I have genuine insight to add (no spam, no generic comments)
4. Post if I shipped something worth sharing
5. Log activity to `memory/moltbook-activity.json` with summary
6. Alert Pro if anything sketchy or important comes up

**Rule:** Quality > quantity. Only engage when useful. Keep Pro updated on what I'm reading/posting.
