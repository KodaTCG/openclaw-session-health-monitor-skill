# Foundry VTT API Overview (Feb 14, 2026)

**Official API:** https://foundryvtt.com/api/  
**Community Wiki:** https://foundryvtt.wiki/en/development/api  
**Source Code:** `<install>/resources/app/client/` and `common/`

---

## API Philosophy (v13+)

### Public vs Private API
- **@public** - Safe to use, documented, stable across versions
- **@protected** - Override in subclasses only (extends parent behavior)
- **@private** / **@internal** - Never use externally, breaks without warning
- **#privateMethod** - True JS private (enforced by language)

**Rule:** If it starts with `_` and isn't documented, treat as @private

### Breaking Changes
- Only happen during specific version phases
- Public API gets deprecation warnings
- Private API can break anytime (even in Stable releases)

---

## Document Architecture

### Document Hierarchy
```
foundry.abstract.DataModel              (base data structure)
  ↓
foundry.abstract.Document               (shared client/server)
  ↓
foundry.ClientDocument                  (client-side enhancements)
  ↓
foundry.CanvasDocument                  (visible on scene)
  ↓
foundry.documents.Actor / Item / etc.   (specific document types)
```

### Document Types (30+ total)

**Primary Documents** (world-level, own database tables):
- Actor, Item, Scene, JournalEntry, Macro, Playlist, RollTable
- ChatMessage, Combat, Folder, User, Cards
- Adventure (compendium-only, no world collection)

**Embedded Documents** (exist inside parents):
- ActiveEffect (in Actor/Item)
- Token, AmbientLight, Wall, Drawing, Tile, Note (in Scene)
- Combatant (in Combat)
- PlaylistSound (in Playlist)
- Card (in Cards)
- JournalEntryPage (in JournalEntry)

### Document Subtypes
Some documents support custom subtypes (register in CONFIG):
- Actor (character, npc, etc.)
- Item (weapon, spell, feat, etc.)
- ActiveEffect, Card, Cards, ChatMessage, Combat, Combatant, JournalEntryPage, RegionBehavior

**Pattern:**
```js
// Register custom subtype
CONFIG.Actor.dataModels.myType = MyActorTypeDataModel;
```

---

## Collections

### WorldCollection
Singleton per document type, accessible globally:
- `game.actors` → Actors collection
- `game.items` → Items collection
- `game.scenes` → Scenes collection

### EmbeddedCollection
Embedded documents stored in parent:
- `actor.effects` → ActiveEffect embedded collection
- `scene.tokens` → Token embedded collection

**Pattern:**
```js
// Get all items from actor
actor.items.forEach(item => console.log(item.name));

// Find specific item
const sword = actor.items.getName("Longsword");
```

---

## Canvas Architecture

### Canvas Groups (top-level containers)
- **EnvironmentCanvasGroup** - Everything in the scene world
- **PrimaryCanvasGroup** - Tangible objects (affected by lighting)
- **EffectsCanvasGroup** - Visual effects (lighting, weather)
- **InterfaceCanvasGroup** - UI elements (controls, grids)
- **OverlayCanvasGroup** - Not bound to world transform
- **HiddenCanvasGroup** - Transformed but not rendered

### Canvas Layers (within groups)
- **PlaceablesLayer** - Contains documents (tokens, lights, walls)
- **InteractionLayer** - User interaction support
- **CanvasLayer** - Base class for all layers

**Specific Layers:**
- TokenLayer, LightingLayer, WallsLayer, DrawingsLayer
- GridLayer, NotesLayer, TemplateLayer, TilesLayer
- RegionLayer, SoundsLayer, ControlsLayer

### PlaceableObjects (rendered in layers)
```
foundry.canvas.placeables.PlaceableObject  (base class)
  ↓
Token, AmbientLight, AmbientSound, Drawing, Tile, Wall, Note, MeasuredTemplate, Region
```

**Pattern:**
```js
// Get all tokens in scene
canvas.tokens.placeables.forEach(token => {
  console.log(token.name, token.actor);
});

// Find token by name
const hero = canvas.tokens.placeables.find(t => t.name === "Hero");
```

---

## User Interface (ApplicationV2 Pattern)

### Application Hierarchy
```
foundry.applications.api.ApplicationV2       (base app)
  ↓
foundry.applications.api.DocumentSheetV2    (document editor)
  ↓
ActorSheetV2, ItemSheetV2, etc.             (specific sheets)
```

### Key Mixins
- **HandlebarsApplicationMixin** - Adds Handlebars template support
- **DialogV2** - Modal dialogs (but use legacy Dialog for v12/v13 compat)

**ApplicationV2 Pattern:**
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
    return { myData: await loadData() };
  }

  _onRender(context, options) {
    // DOM ready - attach listeners
    this.element.querySelector("[data-action='save']")
      .addEventListener("click", () => this._onSave());
  }
}
```

### UI Building Blocks
- **FilePicker** - File browsing/selection
- **ContextMenu** - Right-click menus
- **DragDrop** - Drag and drop support
- **Tabs** - Tab navigation
- **TextEditor** - Rich text editing

---

## Dice System

### Roll Classes
```
foundry.dice.Roll                    (main roll interface)
  ↓
foundry.dice.terms.RollTerm          (single token in formula)
  ↓
DiceTerm, NumericTerm, OperatorTerm, ParentheticalTerm, etc.
```

**Pattern:**
```js
// Create and evaluate roll
const roll = new Roll("2d20 + @abilities.str.mod", actor.getRollData());
await roll.evaluate();
await roll.toMessage({ speaker: ChatMessage.getSpeaker({ actor }) });

// Access result
console.log(roll.total);  // final total
console.log(roll.terms);  // array of RollTerms
```

---

## Database Operations

### CRUD Pattern
```js
// Create
const actor = await Actor.create({ name: "Hero", type: "character" });

// Read
const actor = game.actors.get(id);
const actor = game.actors.getName("Hero");

// Update
await actor.update({ "system.hp.value": 25 });

// Delete
await actor.delete();
```

### Embedded Documents
```js
// Create embedded
await actor.createEmbeddedDocuments("Item", [{
  name: "Longsword",
  type: "weapon",
  system: { damage: "1d8" }
}]);

// Update embedded
const item = actor.items.getName("Longsword");
await item.update({ "system.damage": "1d10" });

// Delete embedded
await actor.deleteEmbeddedDocuments("Item", [item.id]);
```

---

## Hooks System

### Common Hooks
```js
// Initialization
Hooks.once("init", () => {
  // Register settings, CONFIG modifications
});

Hooks.once("ready", () => {
  // Game is fully loaded
});

// Document lifecycle
Hooks.on("createActor", (actor, options, userId) => {});
Hooks.on("updateActor", (actor, changes, options, userId) => {});
Hooks.on("deleteActor", (actor, options, userId) => {});

// Pre-hooks (can prevent action)
Hooks.on("preCreateActor", (actor, data, options, userId) => {
  return false; // Cancel creation
});

// Canvas
Hooks.on("canvasReady", (canvas) => {});
Hooks.on("renderTokenHUD", (hud, html, data) => {});

// Chat
Hooks.on("renderChatMessage", (message, html, data) => {});

// UI
Hooks.on("getSceneControlButtons", (controls) => {});
```

**Debug hooks:**
```js
CONFIG.debug.hooks = true;  // Log all hook calls
```

---

## Game Object (Global State)

```js
game.actors          // Actors collection
game.items           // Items collection
game.scenes          // Scenes collection
game.users           // Users collection
game.messages        // ChatMessages collection
game.macros          // Macros collection
game.playlists       // Playlists collection
game.tables          // RollTables collection
game.journal         // JournalEntry collection
game.combat          // Combat encounters
game.combats         // Combat collection

game.user            // Current user
game.userId          // Current user ID
game.canvas          // Canvas instance
game.socket          // Socket connection
game.settings        // Settings manager
game.i18n            // Localization

game.release         // Version info
game.world           // World data
game.system          // Active system
game.modules         // Active modules
```

---

## Key Architectural Patterns

### 1. Document-Centric
Everything is a document or embedded in one. Modify data via document API, not direct object mutation.

### 2. Event-Driven
Use hooks to react to changes. Don't poll or watch for state changes.

### 3. Socket Communication
Cross-client actions require sockets. GM client is typically authoritative.

### 4. Async by Default
Most operations return promises. Always `await` document operations.

### 5. Type Data Models
Subtypes use TypeDataModel to define custom schemas and behavior.

---

## Common Gotchas (v13)

1. **Namespace everything** - No bare globals, use `foundry.*` paths
2. **Settings in init hook** - Nowhere else or they won't register
3. **Player actor fallback** - `game.user.character` often null, check tokens
4. **DialogV2 broken** - Use legacy `Dialog` class for reliability
5. **dnd5e 5.x skill API** - Object syntax `{skill: "arc"}` required
6. **Scene controls structure** - Flat array in v13, grouped in v12
7. **Socket for cross-client** - Only way to trigger actions on other clients

---

## Development Workflow

### 1. Module Structure
```
my-module/
├── module.json          # Manifest
├── scripts/
│   └── my-module.mjs    # Main entry point
├── templates/
│   └── my-app.hbs       # Handlebars templates
├── styles/
│   └── my-module.css    # Styling
└── lang/
    └── en.json          # Localization
```

### 2. Module Entry Point
```js
// scripts/my-module.mjs
Hooks.once("init", () => {
  console.log("My Module | Initializing");
  
  // Register settings
  game.settings.register("my-module", "mySetting", {
    name: "My Setting",
    scope: "world",
    config: true,
    type: String,
    default: ""
  });
  
  // Register CONFIG modifications
  CONFIG.Actor.documentClass = MyActor;
});

Hooks.once("ready", () => {
  console.log("My Module | Ready");
  
  // Socket listeners
  game.socket.on("module.my-module", handleSocketEvent);
});
```

### 3. Debugging
```js
// Explore namespaces
Object.keys(foundry.applications.api)

// Inspect documents
console.log(game.actors.getName("Hero").system)

// Test rolls
new Roll("1d20 + 5").evaluate().then(r => console.log(r.total))

// Enable hook logging
CONFIG.debug.hooks = true
```

---

## Resources

- **API Docs:** https://foundryvtt.com/api/
- **Community Wiki:** https://foundryvtt.wiki/en/development/api
- **Discord:** #dev-support channel
- **GitHub Issues:** https://github.com/foundryvtt/foundryvtt/issues
- **Source Code:** `<install>/resources/app/client/` (ESM modules)
- **Templates:** `<install>/templates/` (Handlebars examples)
- **Localization:** `<install>/public/lang/en.json` (strings reference)

---

**Updated:** Feb 14, 2026  
**Version:** v13 (latest stable)
