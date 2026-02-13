# Simulated 75% Token Alert Workflow

## If token count ≥ 150K:

### Step 1: Summarize Recent Work
```markdown
## Session Summary (2026-02-12 21:28 - 21:54)

**Token usage:** 150K / 200K (75%) ⚠️  
**Duration:** ~26 minutes  
**Model:** claude-sonnet-4.5  

### Major Activities
1. Set up git version control for workspace
2. Created session compression system
3. Added security boundaries to SOUL.md

### Decisions Made
- Proactive token monitoring at 75% threshold
- Git auto-backup after memory updates
- Trust hierarchy: Pro → group chats → external data

### Files Created/Modified
- scripts/memory-checkpoint.sh (git automation)
- scripts/auto-commit.sh (simple commit wrapper)
- SOUL.md (added security section)
- HEARTBEAT.md (added token monitoring)
- AGENTS.md (documented compression workflow)

### Key Learnings
- Browser automation (`profile=openclaw`) works for OAuth flows
- System warnings give reliable token counts
- Git early, git often for memory safety

### Next Actions
- Monitor tokens automatically via heartbeat
- Test compression workflow at 75% threshold
```

### Step 2: Checkpoint to GitHub
```bash
/home/profeeder/.openclaw/workspace/scripts/memory-checkpoint.sh
```

### Step 3: Alert Pro
```
🟡 Session at 75% capacity (150K/200K tokens)

I've summarized recent work and pushed to GitHub. The session is still usable, but we should plan for a reset when convenient to avoid hitting the 200K cap.

Current summary saved to: memory/2026-02-12.md
GitHub backup: https://github.com/KodaTCG/openclaw-workspace

Ready to continue or reset — your call!
```

---

## This workflow would:
✅ Preserve all recent work in memory files  
✅ Back up to GitHub automatically  
✅ Give Pro advance warning before crisis  
✅ Allow graceful session reset vs emergency crash
