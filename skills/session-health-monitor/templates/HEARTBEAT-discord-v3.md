# HEARTBEAT.md - Discord Mode v3 (Idempotent + Durable State)

## Session Health Check (FIRST PRIORITY)

**Before anything else, check token usage:**

1. Call `session_status` tool
2. Parse output for token count (format: "115646/200000" or similar)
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

**Check for existing compression today:**
```bash
grep "<!-- COMPRESSED:" memory/$(date +%Y-%m-%d).md
```

If already compressed today at this level, skip to next check. Otherwise:

1. **Add compression marker:**
   ```markdown
   <!-- COMPRESSED: $(date +%H:%M) (XXX tokens, warning level) -->
   ## Session Summary $(date +%H:%M)
   ```

2. **Summarize last 50 messages** (focus on: decisions, actions taken, results)

3. **Append to daily file:**
   ```bash
   echo "[marker + summary]" >> memory/$(date +%Y-%m-%d).md
   ```

4. **Update durable state if needed:**
   - New API keys → `memory/durable-state.md` (API Keys section)
   - Important decisions → `memory/durable-state.md` (Decisions section)
   - Active tasks → `memory/durable-state.md` (Tasks section)

5. **Commit:**
   ```bash
   cd ~/.openclaw/workspace && \
   git add memory/ && \
   git commit -m "Auto-compress: warning (X tokens)" && \
   git push
   ```

6. **Alert Pro:** "Session at X% — light compression done, routing heavy tasks to sub-agents"

7. **Auto-route heavy tasks** to sub-agents (market analysis, reports, multi-card lookups)

### 150K-169K (75-84%) - CRITICAL

**Check compression marker for this level:**
```bash
grep "critical level" memory/$(date +%Y-%m-%d).md
```

If not already compressed at critical level:

1. **Add critical marker + summarize last 100 messages**
2. **Append to daily file** (preserves earlier warning summary)
3. **Update durable state** (extract any new critical context)
4. **Commit and push**
5. **Force ALL tasks to sub-agents** (except simple questions/lookups)
6. **Alert Pro:** "🔴 Session at X% — aggressive compression, all tasks now use sub-agents. Reset recommended soon."

### 170K-184K (85-92%) - EMERGENCY

**Check emergency marker:**
```bash
grep "emergency level" memory/$(date +%Y-%m-%d).md
```

If not marked:

1. **Add emergency marker + summarize last 150 messages**
2. **Append to daily file**
3. **Extract ALL important context to durable state**
4. **Commit and push**
5. **Block image uploads** (explain: session near capacity, use links or reset)
6. **Minimal responses only**
7. **Alert Pro:** "🚨 Session at X% — emergency mode, image uploads blocked. RESET NEEDED ASAP."

### 185K+ (92.5%+) - LOCKDOWN

1. **Emergency summary** (last 200 messages)
2. **Append with lockdown marker**
3. **Save all critical context to durable state**
4. **Force commit and push**
5. **Refuse all non-essential requests**
6. **Alert Pro:** "🔴 CRITICAL: Session at X% — RESET NOW to prevent 413 crash"

---

## File Structure

```
memory/
  2026-02-15.md          # Thread summaries (compressed with markers)
  durable-state.md       # Never compress (config, decisions, tasks)
  context/               # (Optional) Domain-specific persistent data
    pokemon-watchlist.md
    foundry-vtt-patterns.md
```

---

## Compression Marker Format

```markdown
<!-- COMPRESSED: HH:MM (XXX,XXX tokens, LEVEL) -->
## Session Summary HH:MM

[Summary content here]

**Extracted to durable state:**
- Decision: [if any]
- API key: [if any]
- Active task: [if any]
```

**Levels:** warning | critical | emergency | lockdown

---

## Durable State Updates

**When to update:**
- New API keys or credentials discovered
- Important decisions made
- Active tasks added/completed
- Critical context that must survive compression

**How to update:**
1. Read `memory/durable-state.md`
2. Append to appropriate section
3. Add timestamp
4. Commit separately (not part of compression commit)

**Example:**
```markdown
## Important Decisions

**Date:** 2026-02-15 14:30
**Decision:** Implemented idempotent compression with markers
**Reason:** Prevent re-compression of already compressed content
**Impact:** Safer retries, no data loss from double compression
```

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
- Review daily files, update durable state with key learnings
- Check git status, commit documentation changes
- Organize memory files

---

## Token Burn Notes (Discord)

Discord burns tokens 3-5x faster than web/CLI:
- **Images:** 10-30K tokens each
- **Group chat:** Every message in history
- **Long threads:** Multi-participant conversations

**Rule:** Compress early, route aggressively, preserve durable state.

**Sub-Agent Savings:**
- Main session: Spawn (500) + result (5K) = 5.5K tokens
- Sub-agent does heavy work isolated (80K tokens)
- Net savings: 74.5K tokens (93% reduction)

---

**Version:** 3.0 (Idempotent + Durable State)  
**Last Updated:** Feb 15, 2026
