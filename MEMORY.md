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

## Foundry VTT v13 Module Development (Learned Feb 14, 2026)

**Official Docs:** https://foundryvtt.com/api/  
**Community Wiki:** https://foundryvtt.wiki/en/development/api

### Critical v13 Changes (Breaking)

**1. Globals Are Dead — Everything Requires `foundry` Namespace**
- v13 moved all classes behind `foundry.*` namespaces
- Bad namespace reference = **silent script death** (no settings, no hooks, nothing)
- Class definitions execute at module load time, before hooks

```js
// BROKEN in v13
class MyApp extends HandlebarsApplicationMixin(ApplicationV2) {}

// CORRECT
class MyApp extends foundry.applications.api.HandlebarsApplicationMixin(
  foundry.applications.api.ApplicationV2
) {}
```

**Common Namespaces to Memorize:**
- `foundry.applications.api.ApplicationV2`
- `foundry.applications.api.HandlebarsApplicationMixin`
- `foundry.applications.api.DialogV2`
- `foundry.helpers.interaction.KeyboardManager`
- `foundry.canvas.placeables.Token`
- `foundry.applications.sidebar.apps.Compendium`

**2. DialogV2 Callback Bug**
- `DialogV2` callbacks don't reliably pass dialog element as parameter in v13
- **Solution:** Use legacy `Dialog` class (v1 framework) — works on v12 and v13
- You'll get deprecation warning but it won't break until v16

```js
// SAFE — works on v12 and v13
const result = await Dialog.wait({
  title: "My Dialog",
  content: "<div>...</div>",
  buttons: {
    ok: {
      label: "OK",
      callback: (html) => {
        const el = html instanceof HTMLElement ? html : html[0];
        return el.querySelector("input").value;
      }
    }
  }
});
```

**3. Scene Control Buttons API Changed**
- v13: `controls` parameter is **flat array** of tool objects
- v12: `controls` was grouped structure `{ name, tools[] }`

```js
Hooks.on("getSceneControlButtons", (controls) => {
  try {
    // v13: push directly to flat array
    controls.push({
      name: "myTool",
      title: "My Tool",
      icon: "fas fa-dice",
      visible: game.user.isGM,
      button: true,
      onClick: () => doSomething()
    });
  } catch (e) {
    // v12 fallback: find group and push to tools[]
    const tokenGroup = controls.find(c => c.name === "token");
    if (tokenGroup) tokenGroup.tools.push({...});
  }
});
```

**4. dnd5e 5.x Skill Rolling (System v5.2+)**
- Old string-based calls **silently roll d20+0** (no modifiers!)
- New API requires object syntax with 3-letter skill keys

```js
// BROKEN — rolls d20+0, no modifier
await actor.rollSkill("arcana", { chatMessage: true });

// CORRECT for dnd5e 5.x
const rolls = await actor.rollSkill(
  { skill: "arc" },      // object with 3-letter key
  { configure: true }    // options
);
const total = rolls[0].total;

// 3-letter keys: arc, nat, prf, rel, ath, ste, per, ins, itm, inv, med, his, dec, acr, ani, slt, sur
```

**Compatibility Wrapper (5.x → 4.x → Manual):**
```js
async function rollSkill(actor, shortKey, longKey) {
  try {
    // 5.x
    const r = await actor.rollSkill({ skill: shortKey }, { configure: true });
    return Array.isArray(r) ? r[0].total : r.total;
  } catch {
    try {
      // 4.x
      const r = await actor.rollSkill(longKey, { chatMessage: true });
      return Array.isArray(r) ? r[0].total : r.total;
    } catch {
      // Manual roll as last resort
      const mod = actor.system?.skills?.[longKey]?.total ?? 0;
      const roll = new Roll(`1d20 + ${mod}`);
      await roll.evaluate();
      await roll.toMessage({ speaker: ChatMessage.getSpeaker({ actor }) });
      return roll.total;
    }
  }
}
```

### Core Patterns

**Socket Communication (Only Way to Trigger Actions on Other Clients)**
```js
const SOCKET_KEY = "module.my-module";

// Emit
game.socket.emit(SOCKET_KEY, { type: "MY_EVENT", payload: data });

// Listen (register in `ready` hook)
game.socket.on(SOCKET_KEY, ({ type, payload }) => {
  if (type === "MY_EVENT") handleEvent(payload);
});
```

**Storing State**
```js
// Flags (persistent per-document data)
await scene.setFlag("my-module", "myData", { foo: "bar" });
const data = scene.getFlag("my-module", "myData");
await scene.unsetFlag("my-module", "myData");

// Settings (world/client config, register in init hook)
Hooks.once("init", () => {
  game.settings.register("my-module", "mySetting", {
    name: "My Setting",
    scope: "world",   // "world" = GM-only, "client" = per-user
    config: true,     // show in settings UI
    type: String,
    default: ""
  });
});
```

**Player Actor Resolution (Never Trust game.user.character)**
```js
// Many players don't set default character
const actor = game.user.character
  ?? canvas.tokens.placeables.find(
       t => t.actor?.isOwner && t.actor?.hasPlayerOwner
     )?.actor
  ?? null;
```

**Actor Lookup (Support ID + Case-Insensitive Name)**
```js
const actor = game.actors.get(input)  // try as ID first
  ?? game.actors.find(a => a.name.toLowerCase() === input.toLowerCase());
```

**Creating Embedded Documents**
```js
// Add feat to actor
await actor.createEmbeddedDocuments("Item", [{
  name: "My Feat",
  type: "feat",
  img: "icons/path/to/icon.webp",
  system: {
    description: { value: "<p>Description</p>" },
    source: { custom: "My Module" }  // for cleanup later
  }
}]);

// Add Active Effect
await actor.createEmbeddedDocuments("ActiveEffect", [{
  name: "My Effect",
  icon: "icons/path/to/icon.webp",
  origin: "module.my-module",
  changes: [
    { key: "system.abilities.str.bonuses.check", mode: 2, value: "+2" }
  ]
}]);

// Cleanup: delete all items from your module
const ids = actor.items
  .filter(i => i.system?.source?.custom === "My Module")
  .map(i => i.id);
await actor.deleteEmbeddedDocuments("Item", ids);
```

**ApplicationV2 + Handlebars (Standard Pattern)**
```js
class MyApp extends foundry.applications.api.HandlebarsApplicationMixin(
  foundry.applications.api.ApplicationV2
) {
  static DEFAULT_OPTIONS = {
    id: "my-app",
    classes: ["my-app"],
    position: { width: 400, height: "auto" },
    window: { title: "My App", resizable: true }
  };
  static PARTS = {
    main: { template: "modules/my-module/templates/main.hbs" }
  };

  async _prepareContext(options) {
    return { myData: "hello" };
  }

  _onRender(context, options) {
    // DOM ready — attach event listeners
    this.element.querySelectorAll("[data-action='click']")
      .forEach(el => el.addEventListener("click", () => this._onClick()));
  }
}
```

### Common Mistakes (Learn From Pain)

| Mistake | Consequence | Fix |
|---------|-------------|-----|
| Using bare global class names | Script dies at load, nothing works | Use `foundry.applications.api.*` namespace |
| `DialogV2` callback reading DOM | Callback params differ across versions | Use legacy `Dialog` class |
| `actor.rollSkill("arcana")` on dnd5e 5.x | Flat d20, no modifiers | Use `{skill: "arc"}` object syntax |
| Only checking `game.user.character` | Players without default char can't interact | Fall back to owned tokens on canvas |
| Exact string match for actor names | Breaks on case mismatch | Support actor ID + case-insensitive name |
| Registering settings outside `init` hook | Settings silently don't appear | Always register in `Hooks.once("init")` |
| `getSceneControlButtons` assuming grouped structure | Button doesn't appear, no error | Push to flat array, try/catch for v12 compat |

### Debugging Tools

```js
// Console namespace explorer
Object.keys(foundry.applications.api)

// Actor data explorer
console.log(game.actors.getName("CharName").system)

// Skill data (keys and paths vary by dnd5e version)
console.log(game.actors.getName("CharName").system.skills)

// Hook logging
CONFIG.debug.hooks = true

// Flag inspector
someDocument.flags["my-module"]

// Roll debugging
new Roll("1d20 + 5").evaluate().then(r => console.log(r.total))
```

### Key Takeaways
- **v13 broke everything silently** — namespaces are mandatory, no error messages
- **Always write compatibility wrappers** for version-dependent APIs (skills, scene controls, dialogs)
- **Sockets are the only cross-client communication** — GM client is typically authoritative
- **Never trust `game.user.character`** — always fall back to owned tokens
- **Flags for document state, Settings for config** — register settings in `init` hook
- **Test across versions** — v12 compat is important, v16 will break legacy `Dialog`

---

## Tool Ideas (Proposed, Not Yet Built)
- Cross-Platform Arbitrage Scanner (TCGPlayer vs eBay vs CardMarket)
- Collection Portfolio Tracker
- Release Calendar + Countdown Bot
- Competitive Meta → Price Predictor
- Bulk Deal Scanner (eBay lot/collection listings)
