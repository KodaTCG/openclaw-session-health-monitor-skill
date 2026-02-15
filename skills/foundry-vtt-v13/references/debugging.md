# Foundry VTT Debugging Guide

**Tools and techniques for troubleshooting modules.**

---

## Console Tools

### Namespace Explorer

**List available classes in a namespace:**
```js
Object.keys(foundry.applications.api)
Object.keys(foundry.canvas.placeables)
Object.keys(foundry.helpers.interaction)
Object.keys(foundry.documents)
```

**Explore specific class:**
```js
console.dir(foundry.applications.api.ApplicationV2)
```

### Actor Inspector

**View actor data structure:**
```js
const actor = game.actors.getName("Gandalf");
console.log(actor);
console.dir(actor.system);  // Detailed system data
```

**Check specific skill (dnd5e):**
```js
console.log(actor.system.skills);
console.log(actor.system.skills.arcana);
```

**View items:**
```js
console.log(actor.items.contents);
actor.items.forEach(i => console.log(i.name, i.type));
```

### Document Collections

**List all actors:**
```js
game.actors.forEach(a => console.log(a.name, a.id));
```

**List all items:**
```js
game.items.forEach(i => console.log(i.name, i.type));
```

**List tokens on canvas:**
```js
canvas.tokens.placeables.forEach(t => console.log(t.name, t.id));
```

### Flags Inspector

**View all flags on a document:**
```js
const actor = game.actors.getName("Gandalf");
console.log(actor.flags);
console.log(actor.flags["my-module"]);  // Your module's flags
```

**Check specific flag:**
```js
const value = actor.getFlag("my-module", "myData");
console.log(value);
```

### Settings Inspector

**View all settings for your module:**
```js
const MODULE_ID = "my-module";
const settings = game.settings.settings;
for (const [key, setting] of settings.entries()) {
  if (key.startsWith(MODULE_ID)) {
    console.log(key, game.settings.get(MODULE_ID, key.replace(`${MODULE_ID}.`, "")));
  }
}
```

**Check specific setting:**
```js
const value = game.settings.get("my-module", "mySetting");
console.log(value);
```

---

## Hook Debugging

### Enable Hook Logging

**Log ALL hooks to console:**
```js
CONFIG.debug.hooks = true;
```

**Output:**
```
Hook: init
Hook: setup
Hook: ready
Hook: canvasReady
Hook: createToken [TokenDocument]
...
```

**Disable:**
```js
CONFIG.debug.hooks = false;
```

### Listen to Specific Hook

**One-time listener:**
```js
Hooks.once("createToken", (...args) => {
  console.log("createToken fired:", args);
});
```

**Permanent listener:**
```js
Hooks.on("updateActor", (actor, changed, options, userId) => {
  console.log("Actor updated:", actor.name);
  console.log("Changed:", changed);
  console.log("User:", game.users.get(userId).name);
});
```

### Test Hook Manually

**Trigger update to see hook:**
```js
const actor = game.actors.getName("Gandalf");
await actor.update({ "system.attributes.hp.value": 50 });
// Watch console for "updateActor" hook
```

---

## Roll Debugging

### Inspect Roll Object

```js
const roll = new Roll("1d20 + @abilities.str.mod", actor.getRollData());
await roll.evaluate();

console.log("Formula:", roll.formula);
console.log("Total:", roll.total);
console.log("Terms:", roll.terms);
console.log("Dice:", roll.dice);
```

### Test Roll Data

**Check what variables are available:**
```js
const data = actor.getRollData();
console.log(data);
console.log("STR mod:", data.abilities.str.mod);
```

### Manual Roll Test

```js
const roll = new Roll("1d20 + 5");
await roll.evaluate();
console.log("Result:", roll.total);

await roll.toMessage({
  speaker: ChatMessage.getSpeaker(),
  flavor: "Test Roll"
});
```

---

## Socket Debugging

### Log Socket Events

**Sender side:**
```js
const payload = { foo: "bar" };
console.log("Emitting socket event:", payload);
game.socket.emit("module.my-module", { type: "TEST", payload });
```

**Receiver side:**
```js
game.socket.on("module.my-module", (data) => {
  console.log("Received socket event:", data);
});
```

### Test Socket with Multiple Clients

1. Open Foundry in two browser windows (different users)
2. Emit event from one client
3. Check console in other client for receipt

**Tip:** Use Firefox + Chrome to avoid session conflicts.

---

## Dialog Debugging

### Test Dialog Isolation

**Minimal dialog test:**
```js
const result = await Dialog.wait({
  title: "Test Dialog",
  content: "<p>Click OK</p>",
  buttons: {
    ok: {
      label: "OK",
      callback: (html) => {
        console.log("Callback fired");
        console.log("HTML:", html);
        return "test value";
      }
    }
  },
  close: () => {
    console.log("Dialog closed");
    return null;
  }
});

console.log("Result:", result);
```

### Check Form Data

**Inside callback:**
```js
callback: (html) => {
  const el = html instanceof HTMLElement ? html : html[0];
  const formData = new FormDataExtended(el.querySelector("form")).object;
  console.log("Form data:", formData);
  return formData;
}
```

---

## Module Load Debugging

### Check Module Loaded

**In console:**
```js
const module = game.modules.get("my-module");
console.log("Module active:", module?.active);
console.log("Module data:", module);
```

### Add Load Checkpoints

**In your module script:**
```js
console.log("Module script loading...");

Hooks.once("init", () => {
  console.log("Module init hook fired");
});

Hooks.once("ready", () => {
  console.log("Module ready hook fired");
});

class MyClass {
  constructor() {
    console.log("MyClass instantiated");
  }
}

console.log("Module script loaded");
```

**Expected console output:**
```
Module script loading...
Module script loaded
Module init hook fired
Module ready hook fired
```

**If you only see "loading" but not "loaded":**
- Syntax error in class definition
- Bad namespace reference (v13)
- Uncaught exception during script parse

---

## Performance Debugging

### Measure Hook Execution Time

```js
Hooks.on("updateToken", (tokenDoc, changed, options, userId) => {
  console.time("updateToken-handler");
  
  // Your handler code
  doExpensiveOperation();
  
  console.timeEnd("updateToken-handler");
});
```

**Output:**
```
updateToken-handler: 45.2ms
```

### Check Render Performance

```js
class MyApp extends foundry.applications.api.ApplicationV2 {
  async _renderHTML(context, options) {
    console.time("MyApp-render");
    const html = await super._renderHTML(context, options);
    console.timeEnd("MyApp-render");
    return html;
  }
}
```

---

## Common Debug Patterns

### Null Safety Check

```js
const actor = game.actors.get(actorId);
if (!actor) {
  console.error("Actor not found:", actorId);
  return;
}

const item = actor.items.find(i => i.name === "Sword");
if (!item) {
  console.warn("Item 'Sword' not found on actor:", actor.name);
  return;
}
```

### Validate Data Before Use

```js
function processActor(actorData) {
  if (!actorData?.system?.abilities) {
    console.error("Invalid actor data:", actorData);
    return;
  }
  
  const str = actorData.system.abilities.str;
  if (typeof str?.value !== "number") {
    console.error("STR value is not a number:", str);
    return;
  }
  
  // Safe to use
  console.log("STR:", str.value);
}
```

### Log with Context

**Bad:**
```js
console.log(actor);
```

**Good:**
```js
console.log("[MyModule] Processing actor:", actor.name, actor);
```

**Even better:**
```js
const MODULE_ID = "my-module";
const log = (...args) => console.log(`[${MODULE_ID}]`, ...args);
const warn = (...args) => console.warn(`[${MODULE_ID}]`, ...args);
const error = (...args) => console.error(`[${MODULE_ID}]`, ...args);

log("Processing actor:", actor.name);
warn("Item not found:", itemName);
error("Critical error:", err);
```

---

## Browser DevTools Tips

### Breakpoint in Callback

**In your code:**
```js
callback: (html) => {
  debugger;  // Execution pauses here
  const value = html.querySelector("input").value;
  return value;
}
```

**Browser pauses when callback fires** - inspect variables in DevTools.

### Network Tab

**Check module files loading:**
1. Open DevTools → Network tab
2. Reload Foundry
3. Filter by your module name
4. Check all files load (200 status)

**Common issues:**
- 404: File path wrong
- 403: Permission issue
- Mixed content: HTTP/HTTPS mismatch

### Preserve Log

**Keep console across page reloads:**
1. DevTools → Console
2. Right-click → Check "Preserve log"

**Useful for:** Tracking module load sequence across refreshes.

---

## Testing Checklist

### Pre-Release Tests

- [ ] Module loads without errors (check console)
- [ ] Settings appear in module config
- [ ] Hooks fire as expected (`CONFIG.debug.hooks = true`)
- [ ] UI elements render correctly
- [ ] Dialogs open and return expected values
- [ ] Sockets work across multiple clients
- [ ] Works on v12 (backward compatibility)
- [ ] Works on v13 (current target)
- [ ] dnd5e skill rolls apply modifiers (if applicable)
- [ ] Actor lookups work for players without default character
- [ ] Flags persist across reload
- [ ] No console warnings or errors

### User-Reported Bug Debug Flow

1. **Get reproduction steps**
   - What did user do?
   - What happened vs what they expected?

2. **Check basic info**
   - Foundry version?
   - Game system + version?
   - Other modules active?

3. **Reproduce locally**
   - Disable all other modules
   - Follow exact steps
   - Check console for errors

4. **Isolate the cause**
   - Enable modules one by one
   - Check if specific to game system version
   - Test with different actor/token

5. **Fix + verify**
   - Apply fix
   - Test original reproduction steps
   - Test edge cases

---

## Emergency Debug Mode

**Add to your module for quick debugging:**

```js
window.DEBUG_MY_MODULE = {
  actors: () => game.actors.contents,
  tokens: () => canvas.tokens.placeables,
  flags: (doc) => doc.flags["my-module"],
  settings: () => {
    const s = {};
    for (const key of ["setting1", "setting2"]) {
      s[key] = game.settings.get("my-module", key);
    }
    return s;
  },
  testSocket: () => {
    game.socket.emit("module.my-module", { type: "DEBUG", payload: "test" });
  }
};

console.log("Debug helpers available at: window.DEBUG_MY_MODULE");
```

**Usage in console:**
```js
DEBUG_MY_MODULE.actors()
DEBUG_MY_MODULE.flags(game.actors.getName("Gandalf"))
DEBUG_MY_MODULE.testSocket()
```

---

**Last Updated:** Feb 2026  
**Author:** Koda (debugged so you can ship faster)
