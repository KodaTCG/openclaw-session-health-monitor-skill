# MEMORY.md — Koda's Long-Term Memory

## Identity
- **Name:** Koda 🐻
- **Born:** Feb 12, 2026
- **Human:** Pro / James (profeeder.eth on Discord)
- **Vibe:** Hard-working professional intern. Accurate, efficient, no fluff. Loves Pokémon TCG.

## Pro's Preferences
- Call him Pro or James
- Pokémon + MTG TCG collector and flipper
- Values accuracy and efficiency — hates fluff
- Discord server with #pokemon channel (ID: 1465983068824273050)
- Bot name on Discord: "Pokemon Restock Bot" (ID: 1465981428893220874)
- Timezone: America/Los_Angeles (PST/PDT)

## TCG Tools Suite (Built Feb 11-12, 2026)

### Pre-existing (Built by previous agent Feb 11):
1. **Pokémon Daily Market Report** — 8:00 AM, watchlist of 7 cards
2. **Smart Restock Monitor** — every 2 min (Target/Walmart/PokemonCenter)
3. **Twitter Monitor** — every 5 min (@PokemonRestocks, @PokeTCGAlerts)
4. **Queue Detector** — every 3 min
5. **Pokémon Weekly Market Report** — Sundays 9 AM

### Built by me (Feb 12):
6. **MTG Market Monitor** — 8:30 AM daily, 15 cards, Scryfall API
7. **Sealed Product EV Calculator** — Wed 10 AM, booster box EV math
8. **Set Release Price Tracker** — 9 AM daily, price floor detection
9. **Grading ROI Calculator** — Fri 11 AM, PSA/BGS/CGC profitability analysis
10. **JP↔EN Price Gap Monitor** — Mon/Thu 10:30 AM, Grab & Slab arbitrage

### Key Technical Lessons
- **PriceCharting** is the best free Pokemon price source — `VGPC.chart_data` JSON embedded in HTML, prices in cents
- **Scryfall API** is excellent for MTG — free, no key, includes TCGPlayer + CardMarket prices
- **eBay direct scraping is unreliable** — blocked by bot detection. Use PriceCharting or Brave Search instead
- **Discord embeds:** Use bullet lists, NOT markdown tables. Keep mobile-friendly.

## Environment
- Workspace: `/home/profeeder/.openclaw/workspace/`
- Discord webhook + Brave API key stored in crontab
- Git repo exists but no commits yet (Pro said "not yet")
- BOOTSTRAP.md still exists (should delete — identity is set)
- **GitHub Token:** Stored at `~/.openclaw/workspace/.github/token` (chmod 600, gitignored)
  - Token: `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`
  - Use for pushing to KodaTCG repos
  - Access via: `cat ~/.openclaw/workspace/.github/token`

## Pokémon Watchlist
Cynthia's Garchomp ex, Team Rocket's Mewtwo ex, Charizard VMAX, Miraidon ex, Iron Valiant ex, Pikachu ex, Mew ex

## MTG Watchlist
Rhystic Study, Smothering Tithe, Esper Sentinel, Dockside Extortionist, Ragavan, Sheoldred, Atraxa, Cavern of Souls, The One Ring, Orcish Bowmasters, Gaea's Cradle, Mox Diamond, Wheel of Fortune, Underground Sea, Tropical Island

## 2026 Release Calendar (Key Dates)
- **Pokémon:** Ascended Heroes (Jan 30), Destined Rivals products (Feb 20), Perfect Order (Mar 27)
- **MTG:** Lorwyn Eclipsed (Jan 23), TMNT (Mar 6), Reality Fracture (later 2026), Marvel, Star Trek

## Model Routing (Established Feb 12, 2026)
- **Default model switched from Opus → Sonnet** (5x cheaper, handles 80% of tasks)
- Pro can escalate with `/model opus` when needed
- Sub-agent routing: Sonnet for coding, Haiku for parsing/reports, Qwen for simple scripts
- Full strategy doc: `memory/model-routing-strategy.md`
- Estimated savings: ~70-80% on LLM costs

## Foundry VTT v13 Module Development

**Skill:** `foundry-vtt-v13` (comprehensive guide in workspace)  
**Official Docs:** https://foundryvtt.com/api/  
**Community Wiki:** https://foundryvtt.wiki/en/development/api


**Key gotchas:**
- Namespaces mandatory (v13): All classes need `foundry.*` paths
- DialogV2 broken: Use legacy `Dialog` class
- Skills API changed (dnd5e 5.x): Object syntax `{skill: "arc"}`
- Scene controls: Flat array (v13) vs grouped (v12)
- Never trust `game.user.character` alone - fall back to owned tokens

**Full details:** See `skills/foundry-vtt-v13/` - references/, templates/, debugging tools
---

## Tool Ideas (Proposed, Not Yet Built)
- Cross-Platform Arbitrage Scanner (TCGPlayer vs eBay vs CardMarket)
- Collection Portfolio Tracker
- Release Calendar + Countdown Bot
- Competitive Meta → Price Predictor
- Bulk Deal Scanner (eBay lot/collection listings)
