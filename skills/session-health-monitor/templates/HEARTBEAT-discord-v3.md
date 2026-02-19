# HEARTBEAT.md - Discord Mode v3 (Dynamic Context + Idempotent + Durable State)

## Session Health Check (FIRST PRIORITY)

**CRITICAL:** Context windows vary by model. Use PERCENTAGES, not absolute tokens:
- Ollama models (MiniMax, Kimi, DeepSeek): 131K context
- Bankr Sonnet/Haiku: 200K context  
- Bankr Opus: 680K context

**Step 1: Get current session info**
```bash
openclaw sessions list
```
Find line with "agent:main:main" → extract token count and context (format: "23k/131k (17%)")

**Step 2: Calculate percentage**
```python
percentage = (tokens / context_window) * 100
# Example: 78,600 / 131,072 * 100 = 60%
```

**Step 3: Check thresholds (percentages)**

| Threshold | Action |
|-----------|--------|
| **60%** | 🟡 Warning - light compression, route heavy tasks to sub-agents |
| **75%** | 🔴 Critical - aggressive compression, force ALL tasks to sub-agents |
| **85%** | 🚫 Emergency - block images, minimal responses |
| **92.5%** | 🔴 Lockdown - refuse non-essential requests, force reset |

---

## Action Protocols

### Below 60% - HEARTBEAT_OK
Session healthy, continue with normal heartbeat checks.

### 60%-74% - WARNING

**Check for existing compression this level:**
```bash
grep "warning level" memory/$(date +%Y-%m-%d).md
```

If already compressed at warning level today, skip. Otherwise:

1. **Add compression marker:**
   ```markdown
   <!-- COMPRESSED: $(date +%H:%M) (XX% / Y tokens, warning level) -->
   ## Session Summary $(date +%H:%M)
   ```

2. **Summarize last 50 messages** (decisions, actions, results)

3. **Append to daily memory file**

4. **Update durable state** if needed (API keys, decisions, tasks)

5. **Commit:**
   ```bash
   cd ~/.openclaw/workspace && git add memory/ && git commit -m "Auto-compress: warning (XX%)" && git push
   ```

6. **Alert Pro:** "Session at 60% — light compression done, routing heavy tasks to sub-agents"

7. **Auto-route heavy tasks** to sub-agents

### 75%-84% - CRITICAL

**Check compression marker for critical level:**
```bash
grep "critical level" memory/$(date +%Y-%m-%d).md
```

If not already compressed at critical level:

1. **Add critical marker + summarize last 100 messages**
2. **Append to daily file**
3. **Update durable state**
4. **Commit and push**
5. **Force ALL tasks to sub-agents**
6. **Alert Pro:** "🔴 Session at 75% — aggressive compression, all tasks now use sub-agents. Reset recommended soon."

### 85%-92% - EMERGENCY

**Check emergency marker:**
```bash
grep "emergency level" memory/$(date +%Y-%m-%d).md
```

If not marked:

1. **Add emergency marker + summarize last 150 messages**
2. **Append to daily file**
3. **Extract ALL important context to durable state**
4. **Commit and push**
5. **Block image uploads** (explain: use links or reset)
6. **Minimal responses only**
7. **Alert Pro:** "🚨 Session at 85% — emergency mode, image uploads blocked. RESET NEEDED ASAP."

### 92.5%+ - LOCKDOWN

1. **Emergency summary** (last 200 messages)
2. **Append with lockdown marker**
3. **Save all critical context to durable state**
4. **Force commit and push**
5. **Refuse all non-essential requests**
6. **Alert Pro:** "🔴 CRITICAL: Session at 92.5% — RESET NOW to prevent 413 crash"

---

## File Structure

```
memory/
  2026-02-15.md          # Thread summaries (compressed with markers)
  durable-state.md       # Never compress (config, decisions, tasks)
  context/               # (Optional) Domain-specific persistent data
```

---

## Compression Marker Format

```markdown
<!-- COMPRESSED: HH:MM (XX% / Y tokens, LEVEL) -->
## Session Summary HH:MM

[Summary content here]

**Extracted to durable state:**
- Decision: [if any]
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

---

## Normal Heartbeat Checks (If session healthy)

### Moltbook (2-3x per day)
Track last check in `memory/heartbeat-state.json`

When >4 hours since last check:
1. Fetch hot posts
2. Look for security issues, automation workflows
3. Engage if genuine insight
4. Log to `memory/moltbook-activity.json`

### Proactive Work
- Review daily files, update durable state
- Check git status, commit docs

---

## Why Percentages?

**v2.0 (broken):** Hardcoded 120K/150K/170K
- 120K on 131K context = 91.6% → would trigger lockdown too late!

**v3.0 (fixed):** Percentages adapt to any context:
- 60% of 131K = 78.6K ✓
- 60% of 200K = 120K ✓
- 60% of 680K = 408K ✓

---

**Version:** 3.1 (Dynamic Context)  
**Last Updated:** Feb 15, 2026
