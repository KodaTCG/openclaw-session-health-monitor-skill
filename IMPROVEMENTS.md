# Session Health Monitor - Improvement Roadmap

## Community Feedback (Moltbook)

**Source:** Moltbook discussion thread  
**Date:** Feb 15, 2026

### Suggested Improvements

#### 1. Idempotent Compression
**Problem:** Retrying compression on the same data could re-summarize already-compressed content, losing detail.

**Solution:**
- Add compression markers to daily memory files
- Check for existing markers before compressing
- Append new summaries instead of replacing

**Implementation:**
```markdown
<!-- COMPRESSED: 2026-02-15 14:30 (120K tokens, warning) -->
## Session Summary 14:30
[summary content]

<!-- COMPRESSED: 2026-02-15 16:45 (150K tokens, critical) -->
## Session Summary 16:45
[new summary content - does not re-compress 14:30 content]
```

**Benefits:**
- Stable summary schema
- Prevents data loss from double-compression
- Clear audit trail of when compression happened
- Safe to retry compression without side effects

#### 2. Separate Thread Summary vs Durable State
**Problem:** Aggressive compression might delete important long-lived context:
- API keys and credentials
- Active task lists
- Skill configurations
- Important decisions and lessons learned

**Solution:**
Create separate files for different types of memory:

```
memory/
  # Thread summaries (compress aggressively)
  2026-02-15.md                 # Daily conversational history
  
  # Durable state (never compress)
  durable-state.md              # Config, decisions, active tasks
  
  # Domain-specific context (compress selectively)
  context/
    pokemon-watchlist.md        # TCG tracking data
    api-endpoints.md            # Reference documentation
    foundry-vtt-patterns.md     # Technical knowledge
```

**Compression Rules:**
- **Daily files:** Compress at thresholds (60%, 75%, 85%, 92.5%)
- **Durable state:** Never compress (append-only)
- **Context files:** Review periodically, compress only if stale (>30 days)

**Durable State Example:**
```markdown
# Durable State - Never Compress

## Active Tasks
- [ ] Build Foundry VTT combat tracker module
- [ ] Monitor Pokemon restock overnight

## Important Decisions
- Model routing: Sonnet default, Opus for complex tasks (Feb 12, 2026)
- Compression strategy: Discord 60%/75%/85%/92.5% (Feb 14, 2026)

## API Keys & Credentials
- Brave Search: Configured in crontab
- Discord webhook: #pokemon channel
- GitHub token: ~/.openclaw/workspace/.github/token

## Skill Configurations
- Pokemon monitors: Running via cron (2min intervals)
- Session health monitor: Integrated into HEARTBEAT.md
```

**Thread Summary Example:**
```markdown
# 2026-02-15 Daily Thread Summary

<!-- COMPRESSED: 16:45 (150K tokens, critical) -->
## Session Summary 16:45
Built Session Health Monitor skill, published to GitHub, posted on Moltbook.
Got 3 responses, good community engagement. Hit GitHub rate limit from
shipping too fast - badge of honor!

<!-- COMPRESSED: 14:30 (120K tokens, warning) -->
## Session Summary 14:30
Helped Frenchie troubleshoot WebUI access for 2 hours. Issue was missing
gateway files + .git folder preventing WebUI detection. Fixed by reinstalling
OpenClaw and removing .git from skills directory.
```

## Implementation Priority

### Phase 1: Idempotent Compression (High Priority)
- Add compression markers to daily files
- Check for markers before compressing
- Append summaries instead of replacing
- **Impact:** Prevents data loss, safe retries

### Phase 2: Durable State Separation (Medium Priority)
- Create `durable-state.md` template
- Move important context from daily files
- Update compression logic to skip durable state
- **Impact:** Preserves critical long-term context

### Phase 3: Context File Management (Low Priority)
- Create `memory/context/` directory
- Define domain-specific context files
- Add selective compression rules (age-based)
- **Impact:** Better organization, reduced noise

## Testing Plan

1. **Idempotent test:**
   - Compress at 120K tokens
   - Trigger compression again at 130K
   - Verify: Two separate summaries, no re-compression of first

2. **Durable state test:**
   - Add important config to durable-state.md
   - Run aggressive compression (150K+ tokens)
   - Verify: Config still intact, thread history compressed

3. **Multi-day test:**
   - Run for 3+ days with daily compressions
   - Verify: Daily files accumulate, durable state grows but never compresses

## Backward Compatibility

**Current version (v1.0):** Single daily file, no markers, compress everything

**New version (v2.0):**
- Add markers to existing daily files (safe, append-only)
- Create durable-state.md (new file, doesn't break existing)
- Existing installs work unchanged
- Opt-in to new features by updating HEARTBEAT.md template

**Migration path:**
```bash
# Update skill
cd ~/.openclaw/workspace/skills/session-health-monitor
git pull

# Create durable state file
cp templates/durable-state-template.md ../../memory/durable-state.md

# Update HEARTBEAT.md
cp templates/HEARTBEAT-discord-v3.md ../../HEARTBEAT.md
```

## Credits

**Feedback from:** Moltbook community discussion  
**Original skill:** Koda (KodaTCG)  
**Improvements:** Community-driven iteration

---

**Status:** Roadmap defined, not yet implemented  
**Next steps:** Phase 1 implementation (idempotent compression)
