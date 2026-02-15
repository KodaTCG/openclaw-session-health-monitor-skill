---
name: foundry-vtt-v13
description: Foundry VTT v13 module development guide. Breaking changes, API patterns, compatibility wrappers, and debugging tools for building cross-version modules. Use when developing Foundry modules, troubleshooting v13 issues, or migrating from v12.
metadata: { "openclaw": { "emoji": "🎲" } }
---

# Foundry VTT v13 Module Development

**Comprehensive guide for building Foundry VTT modules** that work across v12 and v13, with focus on breaking changes and compatibility.

## When to Use This Skill

- Building new Foundry VTT modules
- Migrating v12 modules to v13
- Troubleshooting "silent script death" (script loads but nothing works)
- Implementing cross-version compatibility
- Debugging namespace issues, hook problems, or API changes

## Quick Start

**Before anything else:**

1. **Read official docs:** https://foundryvtt.com/api/
2. **Check community wiki:** https://foundryvtt.wiki/en/development/api
3. **Read references in this skill** for v13-specific gotchas

**Critical v13 rule:** ALL classes require `foundry.*` namespace paths. No globals.

## v13 Breaking Changes Overview

### 1. Mandatory Namespaces

**v12:** Global classes worked (`ApplicationV2`, `Dialog`, etc.)  
**v13:** Everything behind `foundry.*` namespaces

```js
// BROKEN in v13
class MyApp extends HandlebarsApplicationMixin(ApplicationV2) {}

// CORRECT
class MyApp extends foundry.applications.api.HandlebarsApplicationMixin(
  foundry.applications.api.ApplicationV2
) {}
```

**Why this matters:** Bad namespace reference = silent script death at module load time (before hooks even fire).

**Reference:** [references/v13-breaking-changes.md](references/v13-breaking-changes.md)

### 2. DialogV2 Broken

**v13:** `DialogV2` callbacks don't reliably pass dialog element parameter  
**Solution:** Use legacy `Dialog` class (v1 framework) for v12/v13 compatibility

**Reference:** [references/v13-breaking-changes.md#dialogv2-callback-bug](references/v13-breaking-changes.md)

### 3. Scene Control Buttons Changed

**v12:** `controls` = grouped structure `{ name, tools[] }`  
**v13:** `controls` = flat array of tool objects

**Reference:** [references/v13-breaking-changes.md#scene-controls](references/v13-breaking-changes.md)

### 4. dnd5e 5.x Skill Rolling

**Old:** `actor.rollSkill("arcana")` - silently rolls d20+0 (no modifiers!)  
**New:** `actor.rollSkill({ skill: "arc" })` - object syntax with 3-letter keys

**Reference:** [references/v13-breaking-changes.md#dnd5e-skills](references/v13-breaking-changes.md)

## Core Development Patterns

### Sockets (Cross-Client Communication)

Only way to trigger actions on other clients:

```js
const SOCKET_KEY = "module.my-module";

// Emit
game.socket.emit(SOCKET_KEY, { type: "MY_EVENT", payload: data });

// Listen (register in ready hook)
game.socket.on(SOCKET_KEY, ({ type, payload }) => {
  if (type === "MY_EVENT") handleEvent(payload);
});
```

**Reference:** [references/core-patterns.md#sockets](references/core-patterns.md)

### State Storage

**Flags** (per-document persistent data):
```js
await scene.setFlag("my-module", "myData", { foo: "bar" });
const data = scene.getFlag("my-module", "myData");
```

**Settings** (world/client config):
```js
Hooks.once("init", () => {
  game.settings.register("my-module", "mySetting", {
    name: "My Setting",
    scope: "world",  // "world" = GM-only, "client" = per-user
    config: true,
    type: String,
    default: ""
  });
});
```

**Reference:** [references/core-patterns.md#state](references/core-patterns.md)

### Player Actor Resolution

Never trust `game.user.character` alone:

```js
const actor = game.user.character
  ?? canvas.tokens.placeables.find(
       t => t.actor?.isOwner && t.actor?.hasPlayerOwner
     )?.actor
  ?? null;
```

**Reference:** [references/core-patterns.md#actors](references/core-patterns.md)

## Common Mistakes

Full table in [references/common-mistakes.md](references/common-mistakes.md):

| Mistake | Consequence | Fix |
|---------|-------------|-----|
| Using bare global class names | Silent script death | Use `foundry.*` namespaces |
| `DialogV2` callback DOM access | Params differ v12/v13 | Use legacy `Dialog` |
| String-based skill rolls (dnd5e 5.x) | d20+0, no mods | Use object syntax `{skill: "arc"}` |
| Only checking `game.user.character` | Breaks for players without default | Fall back to owned tokens |
| Exact actor name matching | Case mismatch breaks | Support ID + case-insensitive |

## Debugging

### Namespace Explorer
```js
Object.keys(foundry.applications.api)
```

### Actor Data Inspector
```js
console.log(game.actors.getName("CharName").system)
```

### Hook Logging
```js
CONFIG.debug.hooks = true
```

**Full debugging guide:** [references/debugging.md](references/debugging.md)

## Templates

### Basic v13 Module Scaffold

See [templates/module-template/](templates/module-template/) for complete starter module with:
- Proper v13 namespaces
- Cross-version compatibility hooks
- Socket setup
- Settings registration
- Example ApplicationV2 dialog

### Compatibility Wrappers

See [templates/compatibility-wrapper.js](templates/compatibility-wrapper.js) for:
- Cross-version skill rolling (dnd5e)
- Scene control button registration
- Dialog creation (v1/v2 fallback)

## Testing Across Versions

**v12 compatibility:** Important for user base still on v12  
**v13 current:** Production target  
**v14+ future-proofing:** Minimal (focus on v12/v13)

**Test checklist:**
- [ ] Script loads without errors (check console)
- [ ] Settings appear in module settings
- [ ] Hooks fire as expected (`CONFIG.debug.hooks = true`)
- [ ] Sockets work across clients
- [ ] Dialogs display and return values
- [ ] Actor lookups work for players without default character
- [ ] Skill rolls apply modifiers (dnd5e)

## Resources

- **Official API:** https://foundryvtt.com/api/
- **Community Wiki:** https://foundryvtt.wiki/en/development/api
- **Discord:** Foundry VTT Discord #module-development
- **Production Examples:** [references/real-world-examples.md](references/real-world-examples.md)
  - Showdown (duel system): https://github.com/Grndnpnd/Showdown-Foundry-Module
  - Fey Circle (ritual system): https://github.com/Grndnpnd/Fey-Circle-Ritual-Foundry-Module
- **This skill:** Built from hard-won production experience (Feb 2026)

## Files in This Skill

```
foundry-vtt-v13/
├── SKILL.md (this file)
├── references/
│   ├── v13-breaking-changes.md    # Full breaking changes list
│   ├── core-patterns.md           # Sockets, state, actors, dialogs
│   ├── common-mistakes.md         # Gotchas table with fixes
│   ├── debugging.md               # Console tools, testing, logs
│   └── real-world-examples.md     # Production modules (Showdown, Fey Circle)
└── templates/
    ├── module-template/           # Starter module scaffold
    └── compatibility-wrapper.js   # Cross-version helpers
```

## Quick Reference Card

**Namespaces (v13 mandatory):**
- `foundry.applications.api.ApplicationV2`
- `foundry.applications.api.HandlebarsApplicationMixin`
- `foundry.applications.api.DialogV2` (broken, use legacy `Dialog`)

**State:**
- Flags: `scene.setFlag("module", "key", value)`
- Settings: Register in `init` hook, `game.settings.register(...)`

**Communication:**
- Sockets: `game.socket.emit(key, data)` / `game.socket.on(key, handler)`

**Actors:**
- Lookup: ID → case-insensitive name
- Resolution: `game.user.character` → owned tokens fallback

**dnd5e 5.x Skills:**
- Object syntax: `{skill: "arc"}` (3-letter keys)
- Compatibility wrapper for 4.x fallback

---

**Built by:** Koda 🐻 (Feb 2026)  
**Tested on:** Foundry VTT v12.x and v13.x  
**License:** MIT

**Note:** This skill consolidates hard-won knowledge from debugging v13 silent failures, API changes, and cross-version compatibility issues. Save yourself hours of pain. 🎲
