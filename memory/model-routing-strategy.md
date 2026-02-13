# Model Routing Strategy — Koda 🐻

Established: Feb 12, 2026
Approved by: Pro (James)

## Default Model
**Claude Sonnet 4.5** — daily driver for conversations, task execution, reports

## Routing Rules

### 🧠 Opus (bankr/claude-opus-4.6) — "The Architect"
**Cost:** $15/$75 per M tokens (5x Sonnet)
**Use when:**
- Designing new tool architectures or multi-component systems
- Complex debugging that Sonnet can't solve
- Strategic decisions (what to build, how to approach a problem)
- Multi-step reasoning with many dependencies
- Pro explicitly asks for it (`/model opus`)
- Writing or refactoring AGENTS.md, SOUL.md, or system-level docs

**How to escalate:** Pro can type `/model opus` or I can spawn a sub-agent on Opus for specific tasks

### ⚡ Sonnet (bankr/claude-sonnet-4.5) — "The Workhorse" [DEFAULT]
**Cost:** $3/$15 per M tokens
**Use for:**
- Daily conversations with Pro
- Building scripts and tools (sub-agent spawning)
- Running existing tools and reporting results
- Market analysis and research
- Code review and fixes
- Most Discord interactions
- Memory management and file operations

### 💨 Haiku (bankr/claude-haiku-4.5) — "The Sprinter"
**Cost:** $0.80/$4 per M tokens (4x cheaper than Sonnet)
**Use for sub-agents doing:**
- Data parsing and formatting
- Simple file operations
- Cron job report generation (daily market reports)
- Bulk card price lookups
- Template-based Discord messages
- Quick summarization

### 🔧 Qwen3 Coder (bankr/qwen3-coder) — "The Scripter"
**Cost:** $0.30/$1.20 per M tokens (10x cheaper than Sonnet)
**Use for sub-agents doing:**
- Simple Python script fixes
- One-off automation scripts
- Data transformation tasks
- File manipulation

### 🆓 Ollama Kimi K2.5:cloud — "The Free Writer" [PREFERRED FOR DOCS]
**Cost:** $0 (FREE via local Ollama)
**Use for sub-agents doing:**
- **Long document creation** (websites, guides, reports)
- **Strategy guides and reference docs**
- **Market research summaries**
- **Any content generation where quality isn't mission-critical**

### 📝 Kimi K2.5 (bankr/kimi-k2.5) — "The Paid Writer"
**Cost:** $0.60/$2.40 per M tokens
**Use only when:**
- Ollama is down or unavailable
- Need guaranteed quality for critical docs

### 💰 GPT 5 Mini/Nano — "The Penny Pincher"
**Cost:** $0.10-$0.40/$0.40-$1.60 per M tokens
**Use for sub-agents doing:**
- Very simple parsing
- Yes/no decisions
- Data extraction from structured text
- Anything that barely needs intelligence

### 🆓 Ollama MiniMax M2.1:cloud / GLM 4.7:cloud — "The Free Backups"
**Cost:** $0
**Use for:**
- Testing and experimentation
- Non-critical background tasks
- Fallback when other free models are unavailable

## Sub-Agent Routing Table

| Task Type | Model | Reason |
|-----------|-------|--------|
| Build new tool/skill | Sonnet | Good code quality, reasonable cost |
| Fix existing script | Qwen3 Coder | Simple edits, very cheap |
| Generate market report | Haiku | Template-based, fast |
| Write documentation | **Ollama Kimi K2.5:cloud** | **FREE, good prose** |
| Build website/HTML | **Ollama Kimi K2.5:cloud** | **FREE, good at long content** |
| Complex architecture | Opus | Worth the cost for quality |
| Parse/format data | Haiku or GPT 5 Nano | Minimal intelligence needed |
| Research + summarize | Sonnet or Gemini Pro | Need good comprehension |
| Bulk operations | Haiku | Fast, cheap, good enough |

## Cost Comparison (per 1M tokens in/out)

| Model | Input | Output | Relative Cost |
|-------|-------|--------|---------------|
| Opus 4.6 | $15.00 | $75.00 | 100% (baseline) |
| Sonnet 4.5 | $3.00 | $15.00 | 20% |
| GPT 5.2 | $2.50 | $10.00 | 15% |
| Gemini 3 Pro | $1.25 | $10.00 | 12% |
| Haiku 4.5 | $0.80 | $4.00 | 5% |
| Kimi K2.5 | $0.60 | $2.40 | 3% |
| GPT 5 Mini | $0.40 | $1.60 | 2% |
| Qwen3 Coder | $0.30 | $1.20 | 2% |
| Gemini 3 Flash | $0.15 | $0.60 | 1% |
| GPT 5 Nano | $0.10 | $0.40 | 0.5% |
| Ollama models | $0.00 | $0.00 | FREE |

## Estimated Savings

**Before (everything on Opus):** ~$20-28/evening of heavy use
**After (Sonnet default + smart routing):** ~$4-6/evening
**Savings:** ~70-80%
