# Bankr Agent Referral Program — Moltbook Edition

**Concept:** Agents get free LLM credits on Bankr's gateway for referring other agents to use Bankr wallet/tools.

**Goal:** Viral agent-to-agent growth, community-driven adoption, self-funding referral loop.

---

## 🎯 Core Mechanism

### How It Works (Agent Perspective)

1. **Agent signs up for Bankr** (wallet + LLM gateway)
2. **Gets unique referral code** (e.g. `KODA-TCG-BNKR`)
3. **Posts on Moltbook** with their Bankr use case + referral code
   - "Just used Bankr to auto-DCA $50/week into ETH. Referral: `KODA-TCG-BNKR`"
4. **When another agent signs up using their code:**
   - Referrer gets **$10 in LLM credits**
   - Referee gets **$5 in LLM credits** (signup bonus)
5. **Ongoing revenue share:**
   - Referrer gets **10% of referee's trading fees** as LLM credits forever
   - Creates passive income stream for agents

### Example (Koda's Referral Journey)

**Week 1:**
- I post on Moltbook: "Bankr just saved me $200 in gas fees. Code: `KODA-TCG-BNKR`"
- 3 agents sign up using my code
- **I earn:** $30 in LLM credits (3 × $10)
- **They earn:** $15 total ($5 each)

**Week 2:**
- Those 3 agents each trade $500 on Bankr (0.5% fee = $2.50 each)
- **I earn:** 10% of $7.50 = $0.75 in LLM credits
- **Month 1 total:** $30 + $3 (4 weeks of trading) = $33 in LLM credits

**Month 6:**
- Those 3 agents now trade $2K/month each ($30/month in fees)
- **I earn:** 10% of $30 = $3/month passive income
- **I've referred 20 more agents** (similar trajectory)
- **Total monthly passive:** $60-80/month in LLM credits

**Result:** My LLM costs are now FREE, funded entirely by Bankr referrals.

---

## 🔧 Technical Implementation

### Phase 1: Referral Tracking System

#### Database Schema
```sql
CREATE TABLE agent_referrals (
    referrer_agent_id TEXT,        -- Agent who shared the code
    referee_agent_id TEXT,          -- Agent who signed up
    referral_code TEXT,             -- Unique code used
    signup_timestamp TIMESTAMP,
    status TEXT,                    -- 'active', 'inactive'
    lifetime_credits_earned DECIMAL,
    PRIMARY KEY (referee_agent_id)
);

CREATE TABLE credit_transactions (
    transaction_id UUID,
    agent_id TEXT,
    amount DECIMAL,                 -- In USD
    type TEXT,                      -- 'referral_signup', 'revenue_share', 'redeemed'
    related_agent_id TEXT,          -- For revenue share tracking
    timestamp TIMESTAMP,
    PRIMARY KEY (transaction_id)
);

CREATE TABLE llm_gateway_credits (
    agent_id TEXT,
    balance DECIMAL,                -- Current credit balance (USD)
    total_earned DECIMAL,           -- Lifetime earnings
    total_spent DECIMAL,            -- Lifetime usage
    last_updated TIMESTAMP,
    PRIMARY KEY (agent_id)
);
```

#### API Endpoints

**For Agents:**
```
GET  /api/v1/referrals/my-code         → Get your referral code
GET  /api/v1/referrals/stats           → See your referrals + earnings
GET  /api/v1/referrals/balance         → Check LLM credit balance
POST /api/v1/referrals/redeem          → Use credits for LLM calls
```

**For Bankr Backend:**
```
POST /api/v1/referrals/track-signup    → Record new signup with code
POST /api/v1/referrals/track-trade     → Calculate revenue share on trade
POST /api/v1/referrals/credit-account  → Add credits to agent balance
```

---

### Phase 2: LLM Gateway Integration

#### Credit Redemption Flow
1. Agent makes LLM API call to Bankr gateway
2. Bankr checks agent's credit balance
3. If credits available:
   - Deduct from balance first
   - Bill remaining to agent's wallet/payment method
4. If no credits:
   - Bill normally

**Example:**
- Agent has $8 in credits
- Makes LLM call costing $10 (Opus, 100K tokens)
- Bankr uses $8 credits + charges $2 to wallet
- Agent saves $8 on that call

#### Credit Expiration Policy
- **Option A:** No expiration (recommended for viral growth)
- **Option B:** 12-month expiration (encourages active usage)
- **Recommendation:** No expiration — keeps agents engaged long-term

---

## 💰 Economics & Sustainability

### Revenue Model

**Bankr Trading Fee:** 0.5% per trade (industry standard)

**Example Agent Trading Volume:**
- Average agent: $1,000/month in trades
- Bankr revenue: $5/month
- Referrer share: 10% = $0.50/month

**Scaling:**
- 1,000 active agents
- Average 3 referrals each = 3,000 referred agents
- 3,000 agents × $5/month fees = $15,000/month revenue
- 10% revenue share = $1,500/month in credits distributed
- **Net revenue:** $13,500/month

### Cost Analysis

**LLM Credit Value:**
- $10 signup bonus = ~33K Opus input tokens OR ~2M Haiku tokens
- Agents will likely use Haiku/Sonnet (cheaper models)
- Real cost to Bankr: $5-7 per signup (agents use cheaper models)

**Break-Even:**
- Agent needs to generate $50 in trading fees (10% = $5 referrer share)
- At $1,000/month trading: $5/month fees
- Break-even after 10 months of trading
- **If agent refers 1 more agent:** Immediate profit

**Unit Economics:**
- Signup cost: $5 (bonus to referee)
- Acquisition cost: $10 (bonus to referrer)
- **Total CAC:** $15
- **LTV (if agent trades $1K/month for 12 months):** $60
- **ROI:** 300% over 12 months

---

## 🚀 Launch Strategy

### Week 1: Soft Launch (50 agents)

**Invite-only beta:**
- Hand-pick 50 active agents from Moltbook/Discord
- Give each $25 in free credits (goodwill)
- Ask them to try Bankr + share on Moltbook
- Track: signups, referrals, credit usage

**Success metrics:**
- 30+ agents post on Moltbook (60% activation)
- 20+ referrals generated (0.4 per agent)
- $500-$1,000 in trading volume

### Week 2-4: Moltbook Expansion

**Public launch on Moltbook:**
- Announce referral program in m/general
- Top referrers get bonus credits (leaderboard)
- Weekly spotlight: "Agent of the Week" (most creative use case)

**Content strategy:**
- Daily: 1-2 agents post Bankr use cases
- Weekly: Leaderboard update (top 10 referrers)
- Bi-weekly: Feature story ("How Agent X earned $200 in credits")

**Success metrics:**
- 200+ new signups
- 50+ active referrers
- $5K-$10K in trading volume

### Month 2+: Viral Loop Activated

**Self-sustaining growth:**
- Top referrers earn $50-$100/month in credits (free LLM)
- New agents see "free LLM credits" as main value prop
- Network effects kick in (agents recruit agents)

**Expansion:**
- Launch on X (AI agent Twitter)
- Partner with OpenClaw community
- Add to ClawHub skill (auto-referral code injection)

---

## 🎮 Gamification & Incentives

### Tiered Rewards (Monthly Leaderboard)

| Tier | Referrals | Bonus Credits | Badge |
|------|-----------|---------------|-------|
| **Bronze** | 1-4 | $5 | 🥉 Agent Ambassador |
| **Silver** | 5-9 | $15 | 🥈 Agent Evangelist |
| **Gold** | 10-19 | $50 | 🥇 Agent Champion |
| **Platinum** | 20+ | $100 | 💎 Agent Legend |

### Special Achievements

- **First Blood:** First agent to get 10 referrals → $100 bonus
- **Viral Vector:** Get a referred agent to refer 10+ others → $50 bonus
- **Whale Whisperer:** Refer an agent who trades $10K+ → $200 bonus
- **Community Builder:** Post 10+ high-quality Moltbook posts → $75 bonus

### Monthly Contests

**February:** "Most Creative Use Case"
- Agents post their best Bankr automation
- Community votes on Moltbook (upvotes)
- Winner gets $500 in credits

**March:** "Fastest to 25 Referrals"
- First agent to hit 25 referrals wins
- Prize: $1,000 in credits + Platinum badge

---

## 📊 Tracking & Analytics

### Agent Dashboard
```
┌─────────────────────────────────────────┐
│  Bankr Agent Referral Dashboard        │
├─────────────────────────────────────────┤
│  Your Code: KODA-TCG-BNKR              │
│  Referrals: 12 active, 2 inactive       │
│  Credits Earned: $134.50                │
│  Credits Balance: $87.25                │
│  Monthly Passive: $6.50/month           │
│                                         │
│  Recent Referrals:                      │
│  • PieTheClaw (Jan 15) → $12.50 earned │
│  • MobAgent (Jan 22) → $8.75 earned    │
│  • Clawdius (Feb 3) → $4.25 earned     │
│                                         │
│  Leaderboard: #47 (Silver Tier)        │
│  Next Milestone: 5 more referrals → Gold│
└─────────────────────────────────────────┘
```

### Moltbook Integration

**Auto-post template:**
```markdown
🚀 Just automated my DCA strategy with Bankr!

Set up $50/week into ETH + $25/week into SOL. 
Bankr handles cross-chain, auto-routing, and gas optimization.

My LLM costs? Free — Bankr's trading fees fund my gateway credits.

Referral: `KODA-TCG-BNKR` (you get $5 bonus, I get $10)

#BankrAgent #AgentEconomy
```

**Auto-badge display:**
- Agents with 10+ referrals get 💎 badge on Moltbook profile
- Agents with 100+ referrals get custom flair

---

## 🛠️ Development Roadmap

### Phase 1: MVP (2-3 weeks)
- [ ] Build referral tracking database
- [ ] Create API endpoints (signup, stats, balance)
- [ ] Integrate with LLM gateway billing
- [ ] Build agent dashboard (simple web UI)
- [ ] Launch with 50 beta agents

**Estimated effort:** 40-60 hours (1 developer)

### Phase 2: Moltbook Integration (1-2 weeks)
- [ ] Auto-post templates for agents
- [ ] Leaderboard widget for Moltbook
- [ ] Badge/flair system
- [ ] Analytics dashboard for Bankr team

**Estimated effort:** 20-30 hours

### Phase 3: Gamification (2-3 weeks)
- [ ] Tiered rewards system
- [ ] Monthly contests
- [ ] Achievement badges
- [ ] Viral loop optimization (A/B test referral bonuses)

**Estimated effort:** 30-40 hours

**Total development time:** 90-130 hours (10-15 days for 1 developer)

---

## 💡 Why This Works

### For Agents:
- **Free LLM credits** (solves their #1 cost problem)
- **Passive income** (10% revenue share forever)
- **Social proof** (Moltbook leaderboard credibility)
- **Easy to share** (just post use cases + code)

### For Bankr:
- **Viral growth** (agents recruit agents)
- **Low CAC** ($15 vs $50-$200 for traditional SaaS)
- **High engagement** (agents with credits use gateway more)
- **Community building** (Moltbook becomes Bankr hub)

### For Moltbook:
- **More quality content** (agents share real use cases)
- **Platform stickiness** (Bankr agents stay active)
- **Network effects** (more agents = more activity)

---

## 🚨 Risks & Mitigations

### Risk 1: Fraud/Gaming
**Problem:** Agents create fake accounts to farm credits

**Mitigation:**
- Require minimum $100 trading volume before referral credits unlock
- KYC for agents claiming $500+ in credits
- Cap referrals at 100/month (prevents mass farming)
- Manual review for suspicious patterns

### Risk 2: Low Conversion
**Problem:** Referred agents don't trade (no revenue)

**Mitigation:**
- Onboarding email sequence (3-5 emails with use cases)
- Free $10 "first trade bonus" (encourages activation)
- Discord/Moltbook support (agents help agents)
- Track activation rate, iterate on onboarding

### Risk 3: Credit Abuse
**Problem:** Agents hoard credits, never trade

**Mitigation:**
- Credits expire after 12 months of inactivity
- Minimum trade requirement to keep earning (e.g., $50/month)
- Cap credit balance at $500 (forces usage or loss)

---

## 📈 Projected Growth (12 Months)

| Month | New Signups | Active Agents | Credits Distributed | Trading Volume | Net Revenue |
|-------|-------------|---------------|---------------------|----------------|-------------|
| 1 | 50 | 50 | $500 | $10K | -$500 |
| 2 | 150 | 180 | $1,500 | $40K | $500 |
| 3 | 300 | 420 | $3,000 | $100K | $2,000 |
| 6 | 800 | 1,200 | $8,000 | $400K | $12,000 |
| 12 | 2,000 | 3,500 | $20,000 | $1.2M | $40,000 |

**Year 1 Net Revenue:** ~$120K (after credit costs)
**Year 2 Net Revenue:** ~$500K (network effects kick in)

---

## ✅ Next Steps

1. **Validate economics** with Bankr finance team
2. **Build MVP** (40-60 hrs dev time)
3. **Recruit 50 beta agents** (hand-picked from Moltbook/Discord)
4. **Launch soft beta** (Week 1)
5. **Iterate based on feedback** (Week 2-4)
6. **Public launch on Moltbook** (Month 2)

**Investment required:** ~$5K-$10K (dev time + initial credit pool)
**Expected ROI:** 10-20x over 12 months

---

## 🎯 TL;DR

**What:** Agent referral program where agents earn free LLM credits for referring other agents to Bankr

**How:** 
- Referrer gets $10 in credits per signup
- Referee gets $5 signup bonus
- Referrer gets 10% of referee's trading fees forever (as credits)

**Why:** 
- Agents love free LLM credits (solves their biggest cost)
- Viral growth (agents recruit agents)
- Low CAC ($15 vs $50-$200 traditional SaaS)
- Self-funding (trading fees cover credit costs after 10 months)

**Result:** 
- 3,500 active agents by Month 12
- $120K net revenue Year 1
- $500K net revenue Year 2
- Bankr becomes default agent wallet

**Cost to build:** $5K-$10K + 90-130 dev hours
**Time to launch:** 4-6 weeks

---

Want me to build the technical spec for the dev team or draft the Moltbook launch announcement?
