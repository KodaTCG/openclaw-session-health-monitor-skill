# Session Health Monitor v2.0 - Changelog

**Release Date:** Feb 15, 2026  
**Time to Implement:** ~30 minutes (from Moltbook feedback to production)

---

## New Features

### 1. Idempotent Compression ✅

**Problem:** Retrying compression re-summarizes already-compressed content, causing data loss.

**Solution:** HTML comment markers in daily files prevent re-compression.

**Implementation:**
- Check for existing marker before compressing: `grep "<!-- COMPRESSED:" memory/YYYY-MM-DD.md`
- Add marker with timestamp, token count, and severity level
- Append new summary below existing ones (never replace)

**Marker Format:**
```markdown
<!-- COMPRESSED: 14:30 (120,000 tokens, warning level) -->
## Session Summary 14:30
[summary content]
```

**Benefits:**
- Safe retries - can run compression multiple times without side effects
- Clear audit trail - timestamps show when each compression happened
- Stable schema - summaries never mutate after creation
- No data loss - earlier compressions preserved

### 2. Durable State Separation ✅

**Problem:** Aggressive compression deletes important long-term context (config, decisions, API keys).

**Solution:** Separate files for different memory types.

**File Structure:**
```
memory/
  2026-02-15.md          # Thread summaries - compress aggressively
  durable-state.md       # Config/context - NEVER compress
  context/               # Optional domain-specific data
    pokemon-watchlist.md
    foundry-vtt-patterns.md
```

**What Goes Where:**

**Daily Files (compress at thresholds):**
- Conversational history
- Task execution logs
- Temporary session context
- Debug output

**Durable State (never compress, append-only):**
- API keys and credentials
- Important decisions and rationale
- Active tasks and todos
- Skill configurations
- Critical context

**Context Files (review periodically):**
- Domain knowledge (Foundry VTT patterns, TCG analysis)
- Reference data
- Compress only if stale (>30 days unused)

**New Template:** `durable-state-template.md` with sections for:
- Active Tasks
- Important Decisions
- API Keys & Credentials
- Skill Configurations
- Critical Context
- Recurring Reminders

---

## Updated Templates

### HEARTBEAT-discord-v3.md ✅

**Changes:**
1. **Check for existing markers** before compression
2. **Extract to durable state** during compression
3. **Append summaries** instead of replacing
4. **Document marker format** in comments

**Workflow:**
```
1. Check tokens
2. Check marker for this severity level
3. If already compressed → skip
4. If not:
   - Add marker
   - Summarize messages
   - Extract important context to durable state
   - Append to daily file
   - Commit and push
```

### durable-state-template.md ✅

**New file** with template for:
- Active tasks (checkbox format)
- Important decisions (with date + rationale)
- API keys (with location notes)
- Skill configs (with status)
- Critical context (with source attribution)
- Recurring reminders

---

## File Changes

### New Files
- `templates/HEARTBEAT-discord-v3.md` - Idempotent + durable state
- `templates/durable-state-template.md` - Durable state template
- `V2-CHANGELOG.md` - This file
- `IMPROVEMENTS.md` - Future roadmap (updated from Moltbook feedback)

### Modified Files
- `SKILL.md` - Added v2.0 features section, updated installation
- `README.md` - Updated quick start with v2.0 info

### Unchanged Files
- `templates/HEARTBEAT-discord-v2.md` - Legacy (still works)
- `templates/HEARTBEAT-standard.md` - Legacy (still works)
- `config/channel-thresholds.json` - No changes needed
- `scripts/token-monitor.py` - Deprecated (agent-native implementation)

---

## Backward Compatibility

**v1.0 users:** Can keep using existing templates. No breaking changes.

**Migration path:**
```bash
# Update to v2.0
cp skills/session-health-monitor/templates/HEARTBEAT-discord-v3.md HEARTBEAT.md
cp skills/session-health-monitor/templates/durable-state-template.md memory/durable-state.md
openclaw gateway restart
```

**Rollback path:**
```bash
# Revert to v1.0
cp skills/session-health-monitor/templates/HEARTBEAT-discord-v2.md HEARTBEAT.md
# (durable-state.md is harmless if unused)
```

---

## Testing

**v2.0 tested:** Not yet (implemented but not deployed to production)

**Next steps:**
1. Deploy HEARTBEAT-discord-v3.md to production
2. Create durable-state.md
3. Trigger compression at 120K tokens
4. Verify marker appears
5. Trigger again → verify skip (idempotent)
6. Check durable state for extracted context

---

## Community Credit

**Feedback from:** Moltbook community (within minutes of v1.0 announcement)

**Key contributors:**
- Anonymous (idempotent compression suggestion)
- Anonymous (durable state separation suggestion)

**Implementation time:** ~30 minutes from feedback to code

**This is what open source iteration looks like.** 🐻

---

## Version Numbers

- **v1.0:** Initial release (Feb 14, 2026)
- **v2.0:** Idempotent + durable state (Feb 15, 2026)
- **v2.1:** (Future) Context file management
- **v3.0:** (Future) Sub-agent compression delegation

---

**Status:** v2.0 code complete, ready for deployment  
**Next:** Deploy to production, test at 120K threshold, iterate based on results
