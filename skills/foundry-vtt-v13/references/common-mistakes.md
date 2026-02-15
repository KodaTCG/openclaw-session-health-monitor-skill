# Foundry VTT Common Mistakes

**Gotchas learned the hard way, with fixes.**

---

## Quick Reference Table

| Mistake | Consequence | Fix |
|---------|-------------|-----|
| Using bare global class names (v13) | Silent script death at load | Use `foundry.*` namespaces |
| `DialogV2` callback reading DOM | Params differ v12/v13, breaks | Use legacy `Dialog` class |
| `actor.rollSkill("arcana")` on dnd5e 5.x | Rolls d20+0 (no modifiers!) | Use object syntax `{skill: "arc"}` |
| Only checking `game.user.character` | Breaks for players without default char | Fall back to owned tokens on canvas |
| Exact actor name matching | Case mismatch breaks lookup | Support ID + case-insensitive name |
| Registering settings outside `init` hook | Settings silently don't appear | Always register in `Hooks.once("init")` |
| `getSceneControlButtons` assuming grouped structure | Button doesn't appear, no error | Push to flat array, try/catch for v12 |
| Not awaiting `roll.evaluate()` | Race conditions, wrong total | Always `await roll.evaluate()` |
| Socket handler without permission check | Players can trigger GM-only actions | Check `game.user.isGM` in handler |
| Modifying `game.actors` array directly | Doesn't persist, breaks on reload | Use `actor.update()` or `createEmbeddedDocuments()` |
| Using `canvas.tokens.controlled[0]?.actor` | Undefined if no selection | Check length first or use nullish coalescing |
| Hardcoding template paths | Breaks when module name changes | Use `MODULE_ID` constant |
| Not handling dialog close | Returns undefined, code breaks | Provide `close: () => null` callback |
| Assuming hook fires on all clients | Some hooks are client-specific | Use sockets for cross-client updates |
| Setting flags on token instead of document | Token is temporary canvas object | Use `token.document.setFlag()` |

---

## Detailed Explanations

### 1. Bare Global Class Names (v13)

**Wrong:**
```js
class MyApp extends HandlebarsApplicationMixin(ApplicationV2) {
  // Script dies silently - no error, nothing works
}
```

**Why it fails:** v13 moved classes to `foundry.*` namespaces. Using globals causes module load failure before any hooks fire.

**Right:**
```js
class MyApp extends foundry.applications.api.HandlebarsApplicationMixin(
  foundry.applications.api.ApplicationV2
) {
  // Works in v13
}
```

**How to debug:**
- Add `console.log("Module loaded")` at top of script
- If that doesn't print → namespace error in class definition
- Check console for early errors (before hooks)

---

### 2. DialogV2 Callback Parameters

**Wrong:**
```js
const result = await foundry.applications.api.DialogV2.wait({
  buttons: [{
    callback: (event, button, dialog) => {
      // dialog is undefined or wrong type in v13!
      return dialog.querySelector("input").value;  // ERROR
    }
  }]
});
```

**Why it fails:** DialogV2 callback parameters changed between v12 and v13.

**Right:**
```js
const result = await Dialog.wait({
  buttons: {
    ok: {
      callback: (html) => {
        const el = html instanceof HTMLElement ? html : html[0];
        return el.querySelector("input").value;  // Works in v12 and v13
      }
    }
  }
});
```

**Benefits:** Legacy `Dialog` is stable across versions, won't break until v16.

---

### 3. dnd5e Skill Rolling (v5.x)

**Wrong:**
```js
await actor.rollSkill("arcana", { chatMessage: true });
// Rolls: 1d20 + 0 (WRONG - no modifier!)
```

**Why it fails:** dnd5e 5.x changed API to object syntax. String calls silently ignore modifiers.

**Right:**
```js
const rolls = await actor.rollSkill(
  { skill: "arc" },      // 3-letter key
  { configure: true }
);
const total = rolls[0].total;
// Rolls: 1d20 + modifier (CORRECT)
```

**Compatibility wrapper:**
```js
async function rollSkill(actor, shortKey, longKey) {
  try {
    const r = await actor.rollSkill({ skill: shortKey }, { configure: true });
    return Array.isArray(r) ? r[0].total : r.total;
  } catch {
    try {
      const r = await actor.rollSkill(longKey, { chatMessage: true });
      return Array.isArray(r) ? r[0].total : r.total;
    } catch {
      const mod = actor.system?.skills?.[longKey]?.total ?? 0;
      const roll = new Roll(`1d20 + ${mod}`);
      await roll.evaluate();
      await roll.toMessage({ speaker: ChatMessage.getSpeaker({ actor }) });
      return roll.total;
    }
  }
}
```

---

### 4. Player Actor Resolution

**Wrong:**
```js
const actor = game.user.character;
if (!actor) {
  ui.notifications.warn("No character");
  return;
}
// Breaks for players who haven't set default character
```

**Why it fails:** Many players don't set a default character in player config.

**Right:**
```js
const actor = game.user.character
  ?? canvas.tokens.placeables.find(
       t => t.actor?.isOwner && t.actor?.hasPlayerOwner
     )?.actor
  ?? null;

if (!actor) {
  ui.notifications.warn("No character found. Select a token or set default.");
  return;
}
```

**Alternative:** Require token selection:
```js
const tokens = canvas.tokens.controlled;
if (tokens.length === 0) {
  ui.notifications.warn("Select a token first");
  return;
}
const actor = tokens[0].actor;
```

---

### 5. Actor Name Lookup

**Wrong:**
```js
const actor = game.actors.find(a => a.name === "Gandalf");
// Breaks if user types "gandalf" or "GANDALF"
```

**Why it fails:** Case mismatch breaks exact string comparison.

**Right:**
```js
function getActor(input) {
  // Try ID first
  let actor = game.actors.get(input);
  
  // Fall back to case-insensitive name
  if (!actor) {
    actor = game.actors.find(
      a => a.name.toLowerCase() === input.toLowerCase()
    );
  }
  
  return actor;
}
```

---

### 6. Settings Registration

**Wrong:**
```js
Hooks.once("ready", () => {
  game.settings.register("my-module", "mySetting", {...});
  // Settings won't appear in config UI!
});
```

**Why it fails:** Settings must be registered during `init` hook, before config UI is built.

**Right:**
```js
Hooks.once("init", () => {
  game.settings.register("my-module", "mySetting", {
    name: "My Setting",
    scope: "world",
    config: true,
    type: String,
    default: ""
  });
});
```

---

### 7. Scene Control Buttons

**Wrong (v13):**
```js
Hooks.on("getSceneControlButtons", (controls) => {
  const group = controls.find(c => c.name === "token");
  group.tools.push({ name: "myTool", ... });
  // v13: controls is flat array, no tools[] property!
});
```

**Why it fails:** v13 changed structure from grouped to flat array.

**Right (cross-version):**
```js
Hooks.on("getSceneControlButtons", (controls) => {
  try {
    // v13: flat array
    controls.push({ name: "myTool", ... });
  } catch (e) {
    // v12: grouped
    const group = controls.find(c => c.name === "token");
    if (group) group.tools.push({ name: "myTool", ... });
  }
});
```

---

### 8. Roll Evaluation

**Wrong:**
```js
const roll = new Roll("1d20");
roll.evaluate();  // Missing await!
console.log(roll.total);  // Might be undefined (race condition)
```

**Why it fails:** `evaluate()` is async in v13.

**Right:**
```js
const roll = new Roll("1d20");
await roll.evaluate();
console.log(roll.total);  // Always defined
```

---

### 9. Socket Permission Checks

**Wrong:**
```js
game.socket.on("module.my-module", ({ type, payload }) => {
  if (type === "DELETE_TOKEN") {
    const token = canvas.tokens.get(payload.tokenId);
    token.document.delete();  // ANY player can delete tokens!
  }
});
```

**Why it fails:** No permission check - any player can trigger.

**Right:**
```js
game.socket.on("module.my-module", ({ type, payload }) => {
  if (type === "DELETE_TOKEN") {
    if (!game.user.isGM) {
      ui.notifications.warn("Permission denied");
      return;
    }
    const token = canvas.tokens.get(payload.tokenId);
    token.document.delete();
  }
});
```

---

### 10. Direct Array Modification

**Wrong:**
```js
const actor = game.actors.get(id);
actor.items.push({ name: "Sword", type: "weapon", ... });
// Doesn't persist to database!
```

**Why it fails:** `actor.items` is a collection, not a plain array.

**Right:**
```js
await actor.createEmbeddedDocuments("Item", [{
  name: "Sword",
  type: "weapon",
  ...
}]);
```

---

### 11. Token vs Document

**Wrong:**
```js
const token = canvas.tokens.controlled[0];
await token.setFlag("my-module", "data", value);
// Flag disappears on scene reload!
```

**Why it fails:** `token` is temporary canvas object. Flags go on document.

**Right:**
```js
const token = canvas.tokens.controlled[0];
await token.document.setFlag("my-module", "data", value);
// Persists across reloads
```

---

### 12. Dialog Close Handling

**Wrong:**
```js
const result = await Dialog.wait({
  buttons: {
    ok: { callback: () => "value" }
  }
  // No close handler!
});

console.log(result.toUpperCase());  // ERROR if user closed dialog (undefined)
```

**Why it fails:** Closing dialog (X button, ESC) returns `undefined`.

**Right:**
```js
const result = await Dialog.wait({
  buttons: {
    ok: { callback: () => "value" }
  },
  close: () => null  // Explicit close handler
});

if (result) {
  console.log(result.toUpperCase());
}
```

---

### 13. Hook Scope

**Wrong:**
```js
// On GM client
Hooks.on("updateActor", (actor, changed) => {
  ui.notifications.info(`${actor.name} updated`);
  // ONLY GM sees this notification!
});
```

**Why it fails:** Many hooks fire per-client. To notify all clients, use sockets.

**Right:**
```js
Hooks.on("updateActor", (actor, changed, options, userId) => {
  if (game.user.id === userId) {
    // Only the user who made the change
    ui.notifications.info(`${actor.name} updated`);
  }
  
  // OR: Use socket to broadcast
  game.socket.emit("module.my-module", {
    type: "ACTOR_UPDATED",
    payload: { actorName: actor.name }
  });
});
```

---

### 14. Hardcoded Paths

**Wrong:**
```js
const template = "modules/my-cool-module/templates/form.hbs";
// Breaks if you rename module!
```

**Right:**
```js
const MODULE_ID = "my-cool-module";
const template = `modules/${MODULE_ID}/templates/form.hbs`;
```

**Even better:**
```js
// In module.json
{
  "id": "my-cool-module",
  ...
}

// In code
const MODULE_ID = game.modules.get("my-cool-module").id;
const template = `modules/${MODULE_ID}/templates/form.hbs`;
```

---

## Debugging Checklist

When something breaks:

1. **Check console** - Any errors? (including before hooks)
2. **Enable hook debugging** - `CONFIG.debug.hooks = true`
3. **Check namespace** - v13 requires `foundry.*` paths
4. **Verify hook timing** - Settings in `init`, sockets in `ready`
5. **Test with simple actor** - Remove system-specific logic
6. **Check permissions** - Is `game.user.isGM` required?
7. **Verify await** - All async functions awaited?
8. **Check data structure** - Log objects before accessing properties
9. **Test on v12** - Does it work there? (helps isolate v13 issues)
10. **Read error message carefully** - Often points to exact problem

---

**Last Updated:** Feb 2026  
**Author:** Koda (mistakes made so you don't have to)
