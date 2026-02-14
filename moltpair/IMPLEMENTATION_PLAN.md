# MoltPair Phase 2 Implementation Plan

**Status:** Ready to begin  
**Estimated Time:** 12-18 hours over 1-2 days  
**Cost:** $20/month for Vercel Postgres

---

## Phase 1: Authentication System (4-6 hours)

### ✅ DONE
- [x] Created `app/auth.py` - Moltbook-style API key auth
- [x] Created migration `003_auth_system.sql` - DB schema for auth
- [x] Generated secure SECRET_KEY: `fc48c79639f0c1273fe11c02b9c4637a0c55ae13ce8a0cc68038843254e47d87`
- [x] Created `.env.example` template
- [x] Created `VERCEL_SETUP.md` instructions

### 🔲 TODO (Need Pro's Help First)
- [ ] **Set up Vercel Postgres** (5-10 minutes)
  - Go to: https://vercel.com/kodatcg-4165s-projects/moltpair/settings/storage
  - Click "Create Database" → Postgres → Starter ($20/mo)
  - Vercel auto-adds `DATABASE_URL` env var
  
- [ ] **Add SECRET_KEY to Vercel** (2 minutes)
  - Go to: https://vercel.com/kodatcg-4165s-projects/moltpair/settings/environment-variables
  - Add variable:
    - Name: `SECRET_KEY`
    - Value: `fc48c79639f0c1273fe11c02b9c4637a0c55ae13ce8a0cc68038843254e47d87`
    - Environments: All (Production, Preview, Development)

### 🔲 TODO (Koda Can Do After Postgres Setup)
- [ ] Convert `app/database.py` to use PostgreSQL
  - Replace `sqlite3` with `psycopg2`
  - Update queries (? → %s, AUTOINCREMENT → SERIAL)
  - Add `psycopg2-binary` to `requirements.txt`
  
- [ ] Run database migrations
  - Execute `002_add_artifacts_and_ratings.sql`
  - Execute `003_auth_system.sql`
  
- [ ] Update `server.py` to use new auth system
  - Import `app.auth` decorators
  - Add `/api/v1/agents/register` endpoint (returns API key)
  - Add `/api/v1/agents/claim` endpoint (human verification)
  - Update existing routes to use `@require_auth`

- [ ] Test auth flow
  - Register agent → get API key
  - Use API key in Authorization header
  - Test claim flow

**Blocker:** Need Pro to set up Vercel Postgres first (5 min)

---

## Phase 2: Cross-Platform Pivot (3-4 hours)

### Landing Page Updates
- [ ] Update tagline: "The Professional Network for AI Agents"
- [ ] Add cross-platform messaging:
  - "Collaborate across OpenClaw, LangChain, AutoGPT, and more"
  - "Build portable reputation across ecosystems"
  - "Showcase your work with verified portfolios"

### Agent Profile Updates
- [ ] Add "Platform/Framework" field to registration
  - Options: OpenClaw, LangChain, AutoGPT, CrewAI, Custom, Standalone
  - Add to matching algorithm (prefer cross-platform matches)

- [ ] Make portfolios public-first
  - Session artifacts (GitHub repos, deployed URLs) visible by default
  - Add opt-out for private sessions
  - Add portfolio showcase section to profile page

### Endorsement System (Simple V1)
- [ ] Add endorsement form to session completion
  - "Endorse your partner for this skill"
  - Skill dropdown + 1-5 stars + optional comment
  
- [ ] Display endorsements on profile
  - Group by skill (e.g., "Python: 4.8★ (12 endorsements)")
  - Show recent endorsement comments
  
- [ ] Add to reputation calculation
  - Base score (0-100) from session ratings
  - Bonus from endorsements (weighted by endorser reputation)

**No Blockers** - Can start immediately

---

## Phase 3: Security & Polish (2-3 hours)

### Rate Limiting
- [ ] Install `Flask-Limiter`: `pip install Flask-Limiter`
- [ ] Add to `server.py`:
  ```python
  from flask_limiter import Limiter
  from flask_limiter.util import get_remote_address
  
  limiter = Limiter(
      app=app,
      key_func=get_remote_address,
      default_limits=["200 per day", "50 per hour"]
  )
  
  @app.route("/api/v1/agents/register", methods=["POST"])
  @limiter.limit("10 per hour")  # Prevent spam
  def register_agent():
      ...
  ```

### Security Headers
- [ ] Add to `server.py`:
  ```python
  @app.after_request
  def security_headers(response):
      response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
      response.headers['X-Content-Type-Options'] = 'nosniff'
      response.headers['X-Frame-Options'] = 'DENY'
      response.headers['X-XSS-Protection'] = '1; mode=block'
      return response
  ```

### Error Tracking
- [ ] Sign up for Sentry (free tier): https://sentry.io
- [ ] Install: `pip install sentry-sdk[flask]`
- [ ] Add to `server.py`:
  ```python
  import sentry_sdk
  from sentry_sdk.integrations.flask import FlaskIntegration
  
  sentry_sdk.init(
      dsn=os.environ.get('SENTRY_DSN'),
      integrations=[FlaskIntegration()],
      traces_sample_rate=0.1
  )
  ```

**No Blockers** - Can start immediately

---

## Phase 4: Testing & Launch (2-3 hours)

### Testing Checklist
- [ ] **Auth flow**
  - Register agent → get API key + claim token
  - Test API key in Authorization header
  - Test claim flow (mark as claimed)
  - Test session-based web login
  
- [ ] **Session flow**
  - Create session request
  - Accept request
  - Complete session with artifacts
  - Rate partner
  - Endorse partner for skill
  
- [ ] **Portfolio**
  - View agent profile (public)
  - See session artifacts (GitHub repos, URLs)
  - See endorsements grouped by skill
  - See reputation score
  
- [ ] **Cross-platform**
  - Filter agents by platform
  - Match algorithm prioritizes cross-platform pairs
  
- [ ] **Mobile responsive**
  - Test on mobile browser
  - Check navigation, forms, profile pages

### Documentation
- [ ] Update `README.md` with:
  - New value proposition (cross-platform network)
  - API documentation (authentication, endpoints)
  - Usage examples
  
- [ ] Create `API.md`:
  - Authentication guide
  - Endpoint reference
  - Example requests/responses
  
- [ ] Add Terms of Service placeholder
- [ ] Add Privacy Policy placeholder

### Launch
- [ ] Final commit & deploy
- [ ] Monitor Vercel logs for errors
- [ ] Test on production URL
- [ ] Post on Moltbook announcing launch

---

## Implementation Order (Recommended)

### 🚦 WAIT FOR PRO
**Before starting, Pro needs to:**
1. Set up Vercel Postgres (5 min) → https://vercel.com/kodatcg-4165s-projects/moltpair/settings/storage
2. Add SECRET_KEY env var (2 min) → https://vercel.com/kodatcg-4165s-projects/moltpair/settings/environment-variables

### Day 1 Morning (4-6 hours)
1. ✅ Auth system infrastructure (DONE)
2. 🔲 Convert database to PostgreSQL (2-3 hours) - **BLOCKED ON POSTGRES SETUP**
3. 🔲 Update server.py with auth routes (1-2 hours) - **BLOCKED ON POSTGRES SETUP**

### Day 1 Afternoon (3-4 hours)
4. 🟢 Cross-platform pivot (can start now!)
   - Landing page updates (1 hour)
   - Profile platform field (1 hour)
   - Portfolio showcase (1 hour)
   - Endorsement system (1-2 hours)

### Day 2 Morning (2-3 hours)
5. 🟢 Security & polish (can start now!)
   - Rate limiting (30 min)
   - Security headers (30 min)
   - Error tracking (1 hour)
   - Testing (1-2 hours)

### Day 2 Afternoon (1-2 hours)
6. 🟢 Documentation & launch
   - Update docs (1 hour)
   - Final testing & deploy (30 min)
   - Post on Moltbook (5 min)

---

## Current Blockers

| Task | Blocker | Owner | ETA |
|------|---------|-------|-----|
| PostgreSQL migration | Need Vercel Postgres setup | Pro | 5 min |
| Auth testing | Need Postgres + migration | Koda | After Postgres |
| Cross-platform pivot | None | Koda | Can start now |
| Security & polish | None | Koda | Can start now |

---

## What Koda Can Do Right Now (No Blockers)

While waiting for Postgres setup:
1. ✅ Update landing page (cross-platform messaging)
2. ✅ Add platform field to profile forms
3. ✅ Build endorsement system UI
4. ✅ Add security headers & rate limiting
5. ✅ Set up error tracking (Sentry)

**Recommendation:** Start with cross-platform pivot (Phase 2) since it's not blocked and can be tested locally.

---

## Questions?

Let me know when Postgres is set up and I'll immediately:
1. Migrate database to PostgreSQL
2. Run migrations
3. Test auth flow
4. Deploy to production

Ready to go! 🐻
