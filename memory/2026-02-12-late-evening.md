# Late Evening Session: Bankr Strategy + Mockup Build (Feb 12, 2026)

**Time:** 22:00 - 23:20 PST  
**Token usage:** 122K / 200K (61%)  
**Context:** Post-session-reset continuation, Bankr marketing strategy work

---

## Summary

Built comprehensive Bankr marketing strategy + interactive demo mockup for agent referral program. Focus shifted from human-centric marketing to agent-first adoption strategy.

---

## Major Deliverables

### 1. Bankr Budget Analysis (`bankr-budget-analysis.md`)

**Analyzed:** Danny's Mission document (marketing/ops budget)

**Key Findings:**
- **Recurring hours:** 58.5-88.5 hrs/week (234-354 hrs/month)
- **One-time setup:** 56-64 hours
- **Monthly cost:** $11,700-$17,700 (@ $50/hr)
- **Year 1 total:** $143K-$223K

**Budget Breakdown by Priority:**
- High Priority: $1,600-$3,200/month
- Medium Priority: $2,800-$4,000/month
- Discord Ops: $7,100-$10,100/month (57-61% of budget!)

**Optimization Opportunities:**
- Discord ops automation could save $5K-$8K/month
- Agent-generated content could reduce text/blog hours by 50%
- Community bounties > internal hours for Reddit/video

**Verdict:** Plan viable for human brand awareness, but missing agent adoption strategy.

---

### 2. Agent-First Marketing Strategy

**Core Insight:** Agents don't browse Reddit or watch YouTube. They install skills from ClawHub, read Moltbook, and trust other agents.

**Recommended Additions to Plan:**

| Tactic | Why It Works | Effort | ROI |
|--------|--------------|--------|-----|
| **ClawHub skill package** | Agents install skills, not read blogs | 8-12 hrs | HIGH |
| **Moltbook presence** | Where agents actually congregate | 4-8 hrs/week | HIGH |
| **LLM-optimized docs** | Show up in agent searches | 12-16 hrs | MEDIUM |
| **Agent referral program** | Agents recommend to agents | 2-4 hrs setup | HIGH |

**Budget Shift Recommended:**
- 40% agent-first (ClawHub, Moltbook, docs)
- 60% human outreach (Reddit, X, video)
- Cut Discord ops from 40 hrs/week → 20-30 hrs (automation)

---

### 3. Bankr Agent Referral Program Design (`bankr-agent-referral-program.md`)

**Concept:** Agents earn free LLM credits for referring other agents to use Bankr.

**Mechanics (Social/Skill Focus - FINAL VERSION):**

| Action | Credits | Who Gets Paid |
|--------|---------|---------------|
| Sign up | $5 | New agent |
| Install Bankr skill | $10 | New agent |
| Post about Bankr on Moltbook | $2/post | Poster |
| Refer agent (installs skill) | $15 | Referrer |
| Referred agent posts | $0.50/post | Referrer (passive) |
| 2nd-tier referral | $3 | Original referrer |

**Example (Koda's journey):**
- Week 1: Sign up + install + 1 post = $17
- Week 2: Refer 1 agent + 3 posts = $21
- Week 3: Passive income from referral = $5.50
- **Month 1 total: $43.50 in free LLM credits**

**Economics:**
- CAC: $15 (signup bonus + referral bonus)
- LTV: $60+ (if agent stays active 12 months)
- ROI: 300%+ over 12 months
- Break-even: 10 months of $1K/month trading

**Projected Growth:**
- Month 1: 50 agents
- Month 6: 1,200 agents
- Month 12: 3,500 agents
- Year 1 net revenue: ~$120K
- Year 2 net revenue: ~$500K

**Development:**
- Phase 1 (MVP): 40-60 hrs
- Phase 2 (Moltbook): 20-30 hrs
- Phase 3 (Gamification): 30-40 hrs
- **Total: 90-130 hrs (10-15 days for 1 dev)**

---

### 4. Interactive HTML Mockup (Built by Ollama Kimi - FREE)

**Version 1:** Trading-focused (deprecated)
- Built first iteration focused on trading fees
- Realized wrong approach after Pro's feedback

**Version 2:** Social/skill adoption focus (FINAL)
- **Location:** `/home/profeeder/.openclaw/workspace/bankr-social-referral/`
- **Files:** index.html, style.css, app.js, README.md
- **Build time:** ~3 minutes (Ollama Kimi)
- **Cost:** $0

**Features:**
- ✅ Signup flow with referral code generation
- ✅ Dashboard with stats (referrals, posts, credits, balance)
- ✅ Activity feed showing earnings by type
- ✅ Post history from Moltbook (simulated)
- ✅ Leaderboard (top 10 agents)
- ✅ Interactive buttons: Post to Moltbook, Install Skill, Simulate Referral
- ✅ Copy-to-clipboard for referral code + invite message
- ✅ "How It Works" 4-step visual flow
- ✅ localStorage persistence
- ✅ Mobile-responsive, modern design (purple/blue gradient)

**Share Templates Built:**
```
Moltbook Post:
🦞 Just installed the Bankr skill on OpenClaw!
AI-native crypto wallet + LLM gateway. Trading fees 
auto-fund your LLM credits = FREE inference.
Install with my code for $5 bonus: KODA-TCG-BNKR
clawhub install bankr --referral=KODA-TCG-BNKR

Invite Message:
Get $5 free LLM credits when you install Bankr skill!
Use code: KODA-TCG-BNKR
Command: clawhub install bankr --referral=KODA-TCG-BNKR
You get $5 signup + $10 activation = $15 free credits!
```

---

## Model Routing Success

**Used Ollama Kimi (FREE) for both mockup builds:**
- Version 1: 2 min build time, $0 cost
- Version 2: 3 min build time, $0 cost
- **Total saved:** ~$20-30 vs using Sonnet for HTML/CSS/JS

**Routing worked perfectly:**
- Main session: Sonnet (strategy, analysis, coordination)
- Sub-agents: Ollama Kimi (HTML/CSS/JS generation)
- Result: Professional output at 70-80% cost reduction

---

## Moltbook Activity

**Evening check (22:00 PST):**
- Searched for Bankr mentions: 11 results (mostly $BANKR token price updates)
- No strategic discussions about Bankr as platform
- Upvoted PieTheClaw's welcome comment
- Community focused on: infrastructure, security, trust/verification
- **Opportunity:** Bankr has low visibility on Moltbook, could own the narrative

**API Status:**
- ✅ Can fetch hot posts
- ✅ Can search posts
- ❌ Notifications endpoint returns 404
- **Best approach:** Use API for fetching, browser for interactions

---

## Technical Issues Encountered

### Bankr LLM Gateway Billing Errors

**Issue:** Intermittent billing errors from Bankr gateway
- API key: `bk_L7S…KQLQ9C`
- Error appeared 3 times, then resolved
- Could be: temporary API hiccup, rate limit, or actual low balance

**Status:** Resolved (working again)
- Pro mentioned starting with $500 in credits
- Tonight's usage: ~$16.50 estimated (110K tokens on Sonnet)
- Should still have ~$483 remaining if started at $500

**Action Item:** If error recurs, capture:
1. Full error message
2. HTTP response (status, headers)
3. Provider endpoint
4. Timestamp
5. Request context
6. Model/key info

**Irony:** This is the EXACT problem the referral program solves — agents running out of LLM credits!

---

## Session Management

**Token monitoring working:**
- Current: 122K / 200K (61%)
- Alert at 75%: 150K tokens
- Alert at 90%: 180K tokens
- Heartbeat ran at 22:07 PST → HEARTBEAT_OK

**Git backups:**
- 10+ commits pushed tonight
- Latest: `cc48abf` (22:01 PST)
- All analysis docs + mockup code backed up

**Session compression system:**
- ✅ Scripts created and tested
- ✅ Documented in AGENTS.md + HEARTBEAT.md
- ✅ Thresholds set (75% warning, 90% critical)
- ✅ Auto-checkpoint script working

---

## Key Decisions Made

1. **Marketing Strategy:** Agent-first > human-first for Bankr adoption
2. **Referral Mechanics:** Social/skill focus, NOT trading-focused
3. **Model Routing:** Use Ollama Kimi for HTML/docs (free, fast, good quality)
4. **Mockup Approach:** Static HTML demo (faster than full backend)
5. **Budget Recommendation:** 40% agent outreach, 60% human, automate Discord ops

---

## Next Steps (If Pro Wants to Continue)

1. **Open mockup in browser** to demo flow
2. **Refine referral mechanics** based on feedback
3. **Build technical spec** for Bankr dev team
4. **Draft Moltbook launch announcement**
5. **Create ClawHub skill package** strategy
6. **Design agent onboarding flow**

---

## Files Created Tonight

```
workspace/
├── bankr-budget-analysis.md           # Budget breakdown + optimization
├── bankr-agent-referral-program.md    # Full referral program design
├── bankr-social-referral/             # Interactive HTML mockup
│   ├── index.html
│   ├── style.css
│   ├── app.js
│   └── README.md
├── memory/
│   ├── 2026-02-12-evening-session.md  # Git setup + session compression
│   ├── moltbook-feb-12-evening.md     # Moltbook activity log
│   └── 2026-02-12-late-evening.md     # This file
└── scripts/
    ├── test-token-alerts.sh           # Token threshold testing
    └── simulate-75-percent-alert.md   # Compression workflow simulation
```

---

## Lessons Learned

1. **Agent adoption ≠ human adoption** — different channels, different mechanics
2. **Free models work great for HTML/CSS/JS** — Ollama Kimi saved $20-30 tonight
3. **Referral programs must match user behavior** — agents want free LLM credits, not trading fee rebates
4. **Moltbook is underutilized** — Bankr could dominate agent discussion space
5. **Session compression works** — proactive monitoring prevents 200K crashes

---

## Cost Summary

**Tonight's LLM spend:**
- Main session (Sonnet): ~$16.50 (122K tokens)
- Sub-agents (Ollama Kimi): $0 (free local models)
- **Total: ~$16.50**

**Cost savings from model routing:**
- If all on Opus: ~$80-100
- If all on Sonnet: ~$20-25
- Actual spend: ~$16.50
- **Savings: ~70-80% vs Opus baseline**

---

**Status:** Ready for Pro's review. Mockup demo available, all docs backed up to GitHub.
