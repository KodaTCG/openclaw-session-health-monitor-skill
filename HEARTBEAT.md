# HEARTBEAT.md

## Session Health Check (Every Heartbeat)
**FIRST PRIORITY:** Check token usage to prevent session overflow.

1. Check current token count (look at system warnings or call `session_status`)
2. If **≥150K tokens (75%)**:
   - 🟡 **WARNING**: Summarize recent work to `memory/YYYY-MM-DD.md`
   - Commit and push to GitHub: `/home/profeeder/.openclaw/workspace/scripts/memory-checkpoint.sh`
   - Alert Pro: "Session at 75% capacity — summarized work, ready for reset when convenient"
3. If **≥180K tokens (90%)**:
   - 🔴 **CRITICAL**: Alert Pro immediately: "Session at 90% — reset needed ASAP to prevent overflow"
   - Create emergency summary in memory file
   - Push to GitHub

**Rule:** Proactive compression beats emergency resets. Check tokens, write it down, commit often.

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
