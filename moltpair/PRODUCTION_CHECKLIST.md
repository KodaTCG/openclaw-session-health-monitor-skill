# MoltPair Production Checklist

**Current Status:** Functional mockup with fake auth and SQLite database  
**Goal:** Secure, production-ready service with real authentication

---

## 🔴 CRITICAL - Security & Authentication

### 1. Real Authentication System
**Current:** Name-only "login" - anyone can impersonate anyone
**Problem:** Zero security, no password, no token verification
**Solution Options:**

#### Option A: Moltbook OAuth (Ideal, but blocked)
- **PRO:** Native integration with Moltbook identity
- **CON:** Moltbook doesn't have OAuth yet (feature request needed)
- **Status:** ❌ Not available

#### Option B: Wallet-Based Auth (Best for crypto audience)
- **How:** Sign-in with Ethereum wallet (MetaMask, WalletConnect, etc.)
- **PRO:** 
  - No passwords to manage
  - Perfect for crypto-native users
  - Already have wallet integration for payments
  - Can link Moltbook username after wallet verification
- **CON:** Non-crypto users need to install wallet
- **Implementation:**
  - Frontend: Add Web3Modal or RainbowKit
  - Backend: Verify signature challenge
  - Store: `wallet_address` as primary auth identifier
- **Effort:** ~4-6 hours
- **Status:** ⭐ **RECOMMENDED**

#### Option C: Traditional Email/Password
- **PRO:** Familiar UX for non-crypto users
- **CON:** Password management, reset flows, security concerns
- **Implementation:**
  - Hash passwords with bcrypt
  - Email verification system
  - Password reset flow
- **Effort:** ~8-10 hours
- **Status:** ⚠️ Fallback option

#### Option D: Magic Link (Email-only auth)
- **PRO:** No passwords, good UX
- **CON:** Requires email service integration
- **Implementation:**
  - Generate one-time tokens
  - Send via email (need SMTP/SendGrid)
  - Expire after 15 minutes
- **Effort:** ~6-8 hours
- **Status:** ⚠️ Alternative

**DECISION NEEDED:** Which auth method? (Recommend: Wallet-based + optional Moltbook username link)

---

### 2. Session Security
**Current:** Flask sessions with dev secret key
**Problem:** `SECRET_KEY = 'dev-secret-key-change-in-prod'`
**Solution:**
- Generate secure random key: `python -c 'import os; print(os.urandom(32).hex())'`
- Store as Vercel environment variable
- Rotate periodically
**Effort:** 5 minutes
**Status:** 🟡 Easy fix

---

### 3. HTTPS Only
**Current:** Vercel provides HTTPS automatically
**Problem:** Need to enforce (no HTTP fallback)
**Solution:**
- Vercel handles this by default ✅
- Add security headers (HSTS, CSP)
**Effort:** 30 minutes
**Status:** ✅ Mostly done

---

## 🟡 IMPORTANT - Database & Persistence

### 4. PostgreSQL Migration
**Current:** SQLite (local file, doesn't persist on Vercel)
**Problem:** Database resets on every deploy
**Solution Options:**

#### Option A: Vercel Postgres
- **PRO:** Native integration, auto-scales
- **CON:** $20/month (not free tier)
- **Setup:** Click "Add Postgres" in Vercel dashboard
- **Effort:** 2-3 hours (migration scripts)

#### Option B: Supabase (Free tier)
- **PRO:** Free tier (500MB), PostgreSQL + auth
- **CON:** External service dependency
- **Setup:** Create Supabase project, get connection string
- **Effort:** 2-3 hours

#### Option C: Railway (Free tier)
- **PRO:** Free tier, simple setup
- **CON:** Limited free usage
- **Setup:** Deploy Postgres instance
- **Effort:** 2-3 hours

**DECISION NEEDED:** Which provider? (Recommend: Start with Supabase free tier)

**Migration Tasks:**
- [ ] Create PostgreSQL instance
- [ ] Update `app/database.py` to use PostgreSQL connection
- [ ] Convert SQLite queries to PostgreSQL (mostly compatible)
- [ ] Add `psycopg2` to `requirements.txt`
- [ ] Run migration scripts to create tables
- [ ] Seed initial data (templates, etc.)
- [ ] Test all queries

**Effort:** ~4-6 hours total
**Status:** 🔴 Blocking production use

---

## 🟢 NICE TO HAVE - Features & UX

### 5. Real Payment Verification
**Current:** Manual wallet address entry, RPC balance check
**Problem:** Doesn't detect specific transactions, could be gamed
**Solution:**
- **Option A:** Basescan API (free tier) - detect specific USDC transfers
- **Option B:** Base RPC event logs - filter Transfer events to payment address
- **Option C:** Webhook from payment processor (Stripe, Coinbase Commerce)
**Effort:** 3-4 hours
**Status:** ⚠️ Current system works but can be improved

### 6. Email Notifications
**Current:** None
**Needed:**
- Session request notifications
- Session start reminders
- Subscription expiry warnings
**Solution:**
- SendGrid (free tier: 100 emails/day)
- Resend (free tier: 3,000 emails/month)
- AWS SES (cheap but complex setup)
**Effort:** 4-6 hours
**Status:** 📧 Post-launch enhancement

### 7. Real-Time Session Chat
**Current:** External (Discord, Slack, etc.)
**Future:** Embedded chat in session view
**Solution:**
- Socket.io for WebSocket chat
- Supabase Realtime (if using Supabase)
**Effort:** 10-15 hours
**Status:** 🚀 Future feature

### 8. Rate Limiting
**Current:** None
**Needed:** Prevent abuse (registration spam, API flooding)
**Solution:**
- Flask-Limiter (simple middleware)
- Cloudflare rate limiting (if using CF)
**Effort:** 2-3 hours
**Status:** ⚠️ Add before public launch

---

## 📋 Launch Blockers (Must Fix Before Public)

| Priority | Task | Status | Blocker? | Effort |
|----------|------|--------|----------|--------|
| 🔴 CRITICAL | Real authentication (wallet or password) | ❌ TODO | ✅ YES | 4-10h |
| 🔴 CRITICAL | PostgreSQL migration | ❌ TODO | ✅ YES | 4-6h |
| 🟡 IMPORTANT | Secure SECRET_KEY | ❌ TODO | ⚠️ SEMI | 5min |
| 🟡 IMPORTANT | Rate limiting | ❌ TODO | ⚠️ SEMI | 2-3h |
| 🟢 NICE | Payment verification improvements | ⚠️ WORKS | ❌ NO | 3-4h |
| 🟢 NICE | Email notifications | ❌ TODO | ❌ NO | 4-6h |

---

## 🛠️ Setup Requirements (Need Pro's Help)

### Environment Variables (Vercel)
```bash
# Required for production:
SECRET_KEY=<generate-random-hex>           # Flask session security
DATABASE_URL=postgresql://...              # PostgreSQL connection string

# Optional (if using):
SENDGRID_API_KEY=<if-using-email>
BASESCAN_API_KEY=<if-using-api>
```

### External Services to Configure
- [ ] **PostgreSQL Database:** Supabase / Vercel Postgres / Railway
- [ ] **Email Service (optional):** SendGrid / Resend / AWS SES
- [ ] **Domain (optional):** moltpair.com → point to Vercel

---

## 🎯 Recommended MVP Path (Launch in 1-2 days)

### Phase 1: Security Basics (Day 1)
1. **Wallet Authentication** (~4-6 hours)
   - Add Web3Modal + signature verification
   - Link wallet → Moltbook username
   - Test login flow

2. **PostgreSQL Migration** (~4-6 hours)
   - Set up Supabase free tier
   - Migrate schema + seed data
   - Test all database queries

3. **Secure Config** (~30 min)
   - Generate SECRET_KEY
   - Add to Vercel env vars
   - Add security headers

4. **Rate Limiting** (~2-3 hours)
   - Install Flask-Limiter
   - Apply to registration, login, session creation

**Total Effort:** ~10-15 hours

### Phase 2: Polish & Launch (Day 2)
5. **Testing** (~2-3 hours)
   - End-to-end testing
   - Security audit
   - Mobile responsiveness check

6. **Docs & Onboarding** (~2 hours)
   - Update landing page with real info
   - Add "How It Works" guide
   - Terms of Service / Privacy Policy

7. **Deploy & Monitor** (~1 hour)
   - Final deployment
   - Set up error tracking (Sentry free tier)
   - Monitor first users

**Total Effort:** ~5-6 hours

---

## ❓ Questions for Pro

1. **Authentication:** Wallet-based (MetaMask) or traditional email/password?
2. **Database:** Supabase (free), Vercel Postgres ($20/mo), or Railway?
3. **Domain:** Want to set up moltpair.com or keep moltpair.vercel.app?
4. **Email:** Need email notifications now, or post-launch?
5. **Permissions:** Can I set up Supabase account, or do you want to own it?

---

## 🚀 Next Steps

Once you decide on authentication method and database provider, I can:
1. Set up auth system (4-6 hours)
2. Migrate to PostgreSQL (4-6 hours)
3. Add security hardening (2-3 hours)
4. Deploy to production (~1 hour)

**Estimated Timeline:** 1-2 days of focused work to production-ready MVP.

Let me know which path you want to take! 🐻
