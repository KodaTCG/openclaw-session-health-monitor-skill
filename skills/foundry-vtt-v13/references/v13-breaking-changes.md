# Foundry VTT v13 Breaking Changes

**Critical changes that break v12 modules silently.**

---

## 1. Mandatory Namespaces

**Impact:** HIGH - Silent script death if wrong

### The Problem

v13 moved all classes behind `foundry.*` namespaces. Using bare global names causes **silent failure** at module load time (before any hooks fire, no error messages).

### Examples

**BROKEN in v13:**
```js
class MyApp extends HandlebarsApplicationMixin(ApplicationV2) {
  // Script dies here - no error, nothing works
}
```

**CORRECT for v13:**
```js
class MyApp extends foundry.applications.api.HandlebarsApplicationMixin(
  foundry.applications.api.ApplicationV2
) {
  // Works!
}
```

### Common Namespaces

| Class | v12 Global | v13 Namespace |
|-------|-----------|---------------|
| ApplicationV2 | `ApplicationV2` | `foundry.applications.api.ApplicationV2` |
| HandlebarsApplicationMixin | `HandlebarsApplicationMixin` | `foundry.applications.api.HandlebarsApplicationMixin` |
| DialogV2 | `DialogV2` | `foundry.applications.api.DialogV2` |
| KeyboardManager | `KeyboardManager` | `foundry.helpers.interaction.KeyboardManager` |
| Token | `Token` | `foundry.canvas.placeables.Token` |
| Compendium | `Compendium` | `foundry.applications.sidebar.apps.Compendium` |

### Debugging Namespace Issues

**Symptom:** Module loads, no errors in console, but nothing happens (no UI, no hooks)

**Diagnosis:**
1. Check console for early errors (before hooks)
2. Add `console.log("Module loaded")` at top of script
3. If that doesn't print → namespace error in class definition

**Fix:** Replace all global class names with `foundry.*` paths

### Namespace Explorer

```js
// In console
Object.keys(foundry.applications.api)
Object.keys(foundry.canvas.placeables)
Object.keys(foundry.helpers.interaction)
```

---

## 2. DialogV2 Callback Bug {#dialogv2-callback-bug}

**Impact:** MEDIUM - Dialog callbacks don't get expected parameters

### The Problem

`DialogV2` callbacks in v13 don't reliably pass the dialog element as a parameter. This breaks DOM access patterns from v12.

**BROKEN in v13:**
```js
const result = await foundry.applications.api.DialogV2.wait({
  buttons: [{
    label: "OK",
    callback: (event, button, dialog) => {
      // dialog is undefined or wrong in v13!
      return dialog.querySelector("input").value;
    }
  }]
});
```

### The Solution

Use **legacy `Dialog` class** (v1 framework). It works on both v12 and v13, won't break until v16.

**CORRECT (v12 and v13):**
```js
const result = await Dialog.wait({
  title: "My Dialog",
  content: "<div><input type='text' /></div>",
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

### Why This Works

- Legacy `Dialog` is v1 framework, stable API
- Callback always receives jQuery-wrapped HTML (convert to element if needed)
- Deprecation warning in v13, but won't break until v16
- By v16, DialogV2 will likely be fixed

### When to Use Each

| Use Case | Recommended |
|----------|-------------|
| Simple confirm dialogs | Legacy `Dialog` |
| Forms with inputs | Legacy `Dialog` |
| Complex UI with multiple buttons | Legacy `Dialog` |
| Future-proof v14+ | Wait for DialogV2 fix |

**Current best practice:** Stick with legacy `Dialog` until v16 forces migration.

---

## 3. Scene Control Buttons API {#scene-controls}

**Impact:** MEDIUM - Buttons don't appear, no error

### The Problem

v13 changed the `controls` parameter structure in `getSceneControlButtons` hook.

**v12 structure:**
```js
controls = [
  {
    name: "token",
    tools: [
      { name: "select", ... },
      { name: "target", ... }
    ]
  },
  {
    name: "measure",
    tools: [...]
  }
]
```

**v13 structure:**
```js
controls = [
  { name: "select", ... },
  { name: "target", ... },
  { name: "ruler", ... }
]
// Flat array, no grouping
```

### Cross-Version Solution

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
    if (tokenGroup && tokenGroup.tools) {
      tokenGroup.tools.push({
        name: "myTool",
        title: "My Tool",
        icon: "fas fa-dice",
        visible: game.user.isGM,
        button: true,
        onClick: () => doSomething()
      });
    }
  }
});
```

### Testing

1. Load module in v13 → button should appear
2. Load module in v12 → button should appear in token controls group
3. No errors in console either way

---

## 4. dnd5e 5.x Skill Rolling {#dnd5e-skills}

**Impact:** CRITICAL - Rolls d20+0 instead of d20+modifier

### The Problem

dnd5e system v5.x changed the skill rolling API. Old string-based calls **silently ignore modifiers** and roll flat d20.

**BROKEN on dnd5e 5.x:**
```js
await actor.rollSkill("arcana", { chatMessage: true });
// Rolls: 1d20 + 0 (WRONG! Ignores arcana modifier)
```

**CORRECT on dnd5e 5.x:**
```js
const rolls = await actor.rollSkill(
  { skill: "arc" },       // Object with 3-letter key
  { configure: true }     // Options
);
const total = rolls[0].total;
// Rolls: 1d20 + modifier (CORRECT)
```

### 3-Letter Skill Keys

| Full Name | 3-Letter Key |
|-----------|--------------|
| arcana | arc |
| nature | nat |
| performance | prf |
| religion | rel |
| athletics | ath |
| stealth | ste |
| perception | per |
| insight | ins |
| intimidation | itm |
| investigation | inv |
| medicine | med |
| history | his |
| deception | dec |
| acrobatics | acr |
| animal handling | ani |
| sleight of hand | slt |
| survival | sur |

### Cross-Version Compatibility Wrapper

```js
async function rollSkill(actor, shortKey, longKey) {
  try {
    // dnd5e 5.x
    const r = await actor.rollSkill({ skill: shortKey }, { configure: true });
    return Array.isArray(r) ? r[0].total : r.total;
  } catch {
    try {
      // dnd5e 4.x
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

// Usage
const result = await rollSkill(actor, "arc", "arcana");
```

### Testing

**Test on dnd5e 5.x:**
1. Roll arcana (should add arcana modifier, not 0)
2. Check chat card shows "1d20 + X" not "1d20 + 0"

**Test on dnd5e 4.x:**
1. Should fall back to string-based call
2. Still applies modifier correctly

---

## 5. Other Breaking Changes

### Embedded Document Creation

**v12:** Some shortcuts worked  
**v13:** Strict structure required

```js
// CORRECT (v12 and v13)
await actor.createEmbeddedDocuments("Item", [{
  name: "My Item",
  type: "feat",
  img: "icons/svg/mystery-man.svg",
  system: {
    description: { value: "<p>Description</p>" },
    source: { custom: "My Module" }
  }
}]);
```

### Hook Registration

**No change**, but reminder: Always register in appropriate hook

```js
// Settings: init hook
Hooks.once("init", () => {
  game.settings.register(...);
});

// Sockets: ready hook
Hooks.once("ready", () => {
  game.socket.on(...);
});
```

### Roll Evaluation

**v13:** `roll.evaluate()` returns a promise

```js
// CORRECT
const roll = new Roll("1d20 + 5");
await roll.evaluate();
console.log(roll.total);
```

---

## Migration Checklist

When updating a v12 module for v13:

- [ ] Replace all global class names with `foundry.*` namespaces
- [ ] Switch DialogV2 to legacy Dialog
- [ ] Update scene control button registration (flat array)
- [ ] Update dnd5e skill rolls to object syntax (if applicable)
- [ ] Test: Script loads without errors
- [ ] Test: UI elements appear
- [ ] Test: Hooks fire (`CONFIG.debug.hooks = true`)
- [ ] Test: Dialogs open and return values
- [ ] Test: Skill rolls apply modifiers (dnd5e)
- [ ] Test on v12 (backward compatibility)

---

**Last Updated:** Feb 2026  
**Foundry Versions:** v12.x, v13.x  
**Author:** Koda (hard-won experience)
