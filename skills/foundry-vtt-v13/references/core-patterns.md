# Foundry VTT Core Development Patterns

**Essential patterns for building modules that work reliably.**

---

## Sockets (Cross-Client Communication) {#sockets}

**Only way to trigger actions on other clients.** GM triggers effect on player's screen, player updates shared state, etc.

### Basic Pattern

```js
const SOCKET_KEY = "module.my-module";

// Emit event (sender)
game.socket.emit(SOCKET_KEY, { 
  type: "MY_EVENT", 
  payload: { foo: "bar" } 
});

// Listen for events (all clients)
Hooks.once("ready", () => {
  game.socket.on(SOCKET_KEY, ({ type, payload }) => {
    if (type === "MY_EVENT") {
      console.log("Received:", payload);
      handleMyEvent(payload);
    }
  });
});
```

### Common Use Cases

**GM-to-Players:**
```js
// GM triggers visual effect on all clients
game.socket.emit("module.my-vfx", {
  type: "SHOW_EFFECT",
  payload: { tokenId: token.id, effect: "explosion" }
});
```

**Player-to-GM:**
```js
// Player requests GM to create item
game.socket.emit("module.my-loot", {
  type: "REQUEST_ITEM",
  payload: { actorId: actor.id, itemName: "Potion" }
});
```

**Broadcast Update:**
```js
// Any client updates shared flag, notifies others to refresh UI
await scene.setFlag("my-module", "counter", newValue);
game.socket.emit("module.my-module", {
  type: "REFRESH_UI",
  payload: { sceneId: scene.id }
});
```

### Authorization Pattern

Always check permissions in socket handler:

```js
game.socket.on(SOCKET_KEY, async ({ type, payload }) => {
  if (type === "DELETE_TOKEN") {
    // Only GM can delete tokens
    if (!game.user.isGM) {
      ui.notifications.warn("Permission denied");
      return;
    }
    
    const token = canvas.tokens.get(payload.tokenId);
    await token.document.delete();
  }
});
```

### Event Types Enum

```js
const EVENTS = {
  SHOW_EFFECT: "SHOW_EFFECT",
  UPDATE_STATE: "UPDATE_STATE",
  REFRESH_UI: "REFRESH_UI"
};

// Emit
game.socket.emit(SOCKET_KEY, {
  type: EVENTS.SHOW_EFFECT,
  payload: {...}
});

// Handle
game.socket.on(SOCKET_KEY, ({ type, payload }) => {
  switch (type) {
    case EVENTS.SHOW_EFFECT:
      showEffect(payload);
      break;
    case EVENTS.UPDATE_STATE:
      updateState(payload);
      break;
  }
});
```

---

## State Storage {#state}

### Flags (Per-Document Persistent Data)

**Use for:** Document-specific state that persists across sessions

```js
// Set
await scene.setFlag("my-module", "myData", { foo: "bar", count: 5 });

// Get
const data = scene.getFlag("my-module", "myData");
console.log(data.count); // 5

// Get with default
const value = scene.getFlag("my-module", "missing") ?? "default";

// Unset
await scene.unsetFlag("my-module", "myData");
```

**Where to use:**
- Scene state: `scene.setFlag(...)`
- Actor state: `actor.setFlag(...)`
- Item state: `item.setFlag(...)`
- Token state: `token.document.setFlag(...)`

**Flags are document-specific** — deleting the document deletes the flags.

### Settings (World/Client Configuration)

**Use for:** Module configuration, user preferences

**Register in init hook:**
```js
Hooks.once("init", () => {
  game.settings.register("my-module", "mySetting", {
    name: "My Setting",
    hint: "Longer description",
    scope: "world",      // "world" = GM-only, "client" = per-user
    config: true,        // Show in module settings UI
    type: String,        // String, Number, Boolean, Object
    default: "default",
    onChange: value => {
      console.log("Setting changed:", value);
    }
  });
});
```

**Access settings:**
```js
// Get
const value = game.settings.get("my-module", "mySetting");

// Set (triggers onChange)
await game.settings.set("my-module", "mySetting", "new value");
```

**Scope types:**
- `"world"`: Stored in world, GM can change, applies to all users
- `"client"`: Stored per-user, each user has own value

**Config visibility:**
- `config: true`: Shows in module settings UI
- `config: false`: Hidden (programmatic only)

### When to Use Which

| Use Case | Use Flags | Use Settings |
|----------|-----------|--------------|
| Scene-specific data | ✅ | ❌ |
| Actor-specific data | ✅ | ❌ |
| User preferences | ❌ | ✅ (client scope) |
| Module configuration | ❌ | ✅ (world scope) |
| Temporary runtime state | ❌ | ❌ (use variables) |
| Persists with document | ✅ | ❌ |

---

## Actor Resolution {#actors}

### Never Trust game.user.character Alone

Many players don't set a default character. Fallback to owned tokens on canvas.

```js
const actor = game.user.character
  ?? canvas.tokens.placeables.find(
       t => t.actor?.isOwner && t.actor?.hasPlayerOwner
     )?.actor
  ?? null;

if (!actor) {
  ui.notifications.warn("No character found. Select a token or set default character.");
  return;
}
```

### Actor Lookup (ID or Name)

Support both actor ID and case-insensitive name:

```js
function getActor(input) {
  // Try as ID first
  let actor = game.actors.get(input);
  
  // Fall back to case-insensitive name
  if (!actor) {
    actor = game.actors.find(
      a => a.name.toLowerCase() === input.toLowerCase()
    );
  }
  
  return actor;
}

// Usage
const actor = getActor("Gandalf");  // Works with "gandalf", "GANDALF", or actor ID
```

### Selected Tokens

```js
const tokens = canvas.tokens.controlled;

if (tokens.length === 0) {
  ui.notifications.warn("Select at least one token");
  return;
}

for (const token of tokens) {
  const actor = token.actor;
  // Do something with actor
}
```

### All Player Characters

```js
const pcs = game.actors.filter(a => a.hasPlayerOwner);

for (const actor of pcs) {
  console.log(actor.name);
}
```

---

## Dialogs {#dialogs}

### Legacy Dialog (Recommended)

Works on v12 and v13, won't break until v16.

**Simple Confirm:**
```js
const confirm = await Dialog.confirm({
  title: "Delete Item?",
  content: "<p>Are you sure?</p>",
  yes: () => true,
  no: () => false,
  defaultYes: false
});

if (confirm) {
  // User clicked Yes
}
```

**Form with Input:**
```js
const result = await Dialog.wait({
  title: "Enter Name",
  content: `
    <form>
      <div class="form-group">
        <label>Name:</label>
        <input type="text" name="name" value="" />
      </div>
    </form>
  `,
  buttons: {
    ok: {
      icon: '<i class="fas fa-check"></i>',
      label: "OK",
      callback: (html) => {
        const el = html instanceof HTMLElement ? html : html[0];
        const name = el.querySelector('[name="name"]').value;
        return name;
      }
    },
    cancel: {
      icon: '<i class="fas fa-times"></i>',
      label: "Cancel",
      callback: () => null
    }
  },
  default: "ok",
  close: () => null
});

if (result) {
  console.log("User entered:", result);
}
```

**Multi-Button:**
```js
const choice = await Dialog.wait({
  title: "Choose Action",
  content: "<p>What do you want to do?</p>",
  buttons: {
    attack: {
      label: "Attack",
      callback: () => "attack"
    },
    defend: {
      label: "Defend",
      callback: () => "defend"
    },
    flee: {
      label: "Flee",
      callback: () => "flee"
    }
  },
  default: "attack",
  close: () => null
});

switch (choice) {
  case "attack": performAttack(); break;
  case "defend": performDefend(); break;
  case "flee": performFlee(); break;
}
```

---

## ApplicationV2 (Advanced UI) {#applicationv2}

### Basic Pattern

```js
class MyApp extends foundry.applications.api.HandlebarsApplicationMixin(
  foundry.applications.api.ApplicationV2
) {
  static DEFAULT_OPTIONS = {
    id: "my-app-{id}",
    classes: ["my-app"],
    tag: "form",
    position: { width: 400, height: "auto" },
    window: { title: "My App", resizable: true },
    actions: {
      submit: MyApp.#onSubmit
    }
  };

  static PARTS = {
    form: {
      template: "modules/my-module/templates/my-app.hbs"
    }
  };

  async _prepareContext(options) {
    return {
      data: this.object,
      fields: this._getFields()
    };
  }

  _onRender(context, options) {
    // DOM ready - attach event listeners if needed
    // (Prefer actions in DEFAULT_OPTIONS)
  }

  static async #onSubmit(event, target) {
    event.preventDefault();
    const formData = new FormDataExtended(target).object;
    console.log("Submitted:", formData);
    this.close();
  }
}

// Usage
const app = new MyApp({ someData: "value" });
app.render(true);
```

### Handlebars Template

```hbs
{{!-- modules/my-module/templates/my-app.hbs --}}
<form>
  <div class="form-group">
    <label>Name:</label>
    <input type="text" name="name" value="{{data.name}}" />
  </div>
  
  <div class="form-group">
    <label>Description:</label>
    <textarea name="description">{{data.description}}</textarea>
  </div>
  
  <button type="submit" data-action="submit">
    <i class="fas fa-save"></i> Save
  </button>
</form>
```

### Actions System

```js
static DEFAULT_OPTIONS = {
  actions: {
    clickButton: MyApp.#onClickButton,
    deleteItem: MyApp.#onDeleteItem
  }
};

static async #onClickButton(event, target) {
  console.log("Button clicked");
}

static async #onDeleteItem(event, target) {
  const itemId = target.dataset.id;
  await Item.get(itemId).delete();
  this.render();  // Re-render app
}
```

```hbs
<button data-action="clickButton">Click Me</button>
<button data-action="deleteItem" data-id="{{item.id}}">Delete</button>
```

---

## Embedded Documents {#embedded-docs}

### Create Items on Actor

```js
await actor.createEmbeddedDocuments("Item", [{
  name: "Magic Sword",
  type: "weapon",
  img: "icons/weapons/swords/sword-broad-blue.webp",
  system: {
    description: { value: "<p>A legendary blade</p>" },
    damage: { parts: [["1d8", "slashing"]] },
    equipped: true,
    source: { custom: "My Module" }  // For cleanup later
  }
}]);
```

### Create Active Effects

```js
await actor.createEmbeddedDocuments("ActiveEffect", [{
  name: "Strength Buff",
  icon: "icons/magic/fire/flame-burning-creature-fist.webp",
  origin: "module.my-module",
  duration: { rounds: 10 },
  changes: [
    {
      key: "system.abilities.str.bonuses.check",
      mode: CONST.ACTIVE_EFFECT_MODES.ADD,  // or mode: 2
      value: "+2"
    }
  ]
}]);
```

### Update Embedded Documents

```js
const item = actor.items.find(i => i.name === "Magic Sword");
await item.update({ "system.equipped": false });
```

### Delete Embedded Documents

```js
// Delete specific items
const ids = actor.items
  .filter(i => i.system?.source?.custom === "My Module")
  .map(i => i.id);
await actor.deleteEmbeddedDocuments("Item", ids);
```

---

## Hooks {#hooks}

### Common Hooks

```js
// Module initialization
Hooks.once("init", () => {
  console.log("Module initializing");
  // Register settings, classes, etc.
});

// Ready (world loaded)
Hooks.once("ready", () => {
  console.log("Module ready");
  // Register sockets, setup UI, etc.
});

// Canvas ready
Hooks.on("canvasReady", (canvas) => {
  console.log("Canvas rendered");
});

// Token creation
Hooks.on("createToken", (tokenDoc, options, userId) => {
  console.log("Token created:", tokenDoc.name);
});

// Chat message
Hooks.on("createChatMessage", (message, options, userId) => {
  console.log("Chat:", message.content);
});

// Combat turn change
Hooks.on("updateCombat", (combat, changed, options, userId) => {
  if (changed.turn !== undefined) {
    console.log("Turn changed");
  }
});
```

### Hook Debugging

```js
CONFIG.debug.hooks = true;  // Log all hooks to console
```

---

## Roll API {#rolls}

### Basic Roll

```js
const roll = new Roll("1d20 + @abilities.str.mod", actor.getRollData());
await roll.evaluate();
console.log("Result:", roll.total);

// Show in chat
await roll.toMessage({
  speaker: ChatMessage.getSpeaker({ actor }),
  flavor: "Strength Check"
});
```

### Conditional Modifiers

```js
const parts = ["1d20"];
const data = actor.getRollData();

if (hasAdvantage) parts.push("1d20kh");  // Keep highest
if (blessed) parts.push("1d4");

const formula = parts.join(" + ");
const roll = new Roll(formula, data);
await roll.evaluate();
```

---

**Last Updated:** Feb 2026  
**Author:** Koda (production patterns)
