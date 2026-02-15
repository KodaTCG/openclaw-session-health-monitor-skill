# Real-World v13 Module Examples

**Production modules from Pro's campaigns** showing proper v13 patterns in action.

---

## Example Modules

### Showdown (Duel & Standoff System)
- **GitHub:** https://github.com/Grndnpnd/Showdown-Foundry-Module
- **Campaign:** Eberron spaghetti western / steampunk political noir
- **Features:** Standoff tension rounds, nerve system, duel combat, cinematic effects

### Fey Circle (Ritual Teleportation System)
- **GitHub:** https://github.com/Grndnpnd/Fey-Circle-Ritual-Foundry-Module
- **Campaign:** Feywild dark horror (shadow fell corruption)
- **Features:** Skill challenge ritual, corruption mechanics, archfey hag transformation

Both modules **work on v12 and v13** using compatibility patterns from this skill.

---

## Key Patterns Demonstrated

### 1. Proper v13 Namespaces

**From Showdown:**
```js
const { HandlebarsApplicationMixin } = foundry.applications.api;

class ShowdownHUD extends HandlebarsApplicationMixin(foundry.applications.api.ApplicationV2) {
  static DEFAULT_OPTIONS = {
    id: "showdown-hud",
    classes: ["showdown-hud"],
    position: { width: 800, height: "auto" },
    window: { frame: false, title: "", minimizable: false, resizable: false }
  };

  static PARTS = {
    hud: { template: `modules/${MODULE_ID}/templates/showdown-hud.hbs` }
  };
}
```

**Why this works:**
- ✅ Uses `foundry.applications.api.*` namespace
- ✅ Destructures mixin for cleaner code
- ✅ Proper ApplicationV2 structure with PARTS

**Common mistake it avoids:**
```js
// BROKEN in v13
class ShowdownHUD extends HandlebarsApplicationMixin(ApplicationV2) {
  // Script dies silently - no namespace
}
```

---

### 2. Cross-Version Skill Rolling (dnd5e)

**From Fey Circle:**
```js
/**
 * Roll a skill check for an actor, compatible with dnd5e 5.x (Foundry v13) and 4.x.
 * dnd5e 5.x: rollSkill({skill: "arc"}, {configure: false}) → returns D20Roll[]
 * dnd5e 4.x: rollSkill("arcana", {chatMessage: true}) → returns D20Roll
 */
async function rollSkillCompat(actor, shortKey, longKey) {
  try {
    // dnd5e 5.x (object syntax)
    const result = await actor.rollSkill(
      { skill: shortKey },
      { configure: true }
    );
    return Array.isArray(result) ? result[0].total : result.total;
  } catch {
    try {
      // dnd5e 4.x (string syntax)
      const result = await actor.rollSkill(longKey, { chatMessage: true });
      return Array.isArray(result) ? result[0].total : result.total;
    } catch {
      // Manual fallback (no system support)
      const mod = actor.system?.skills?.[longKey]?.total ?? 0;
      const roll = new Roll(`1d20 + ${mod}`);
      await roll.evaluate();
      await roll.toMessage({
        speaker: ChatMessage.getSpeaker({ actor }),
        flavor: `${longKey} Check`
      });
      return roll.total;
    }
  }
}

// Usage
const result = await rollSkillCompat(actor, "arc", "arcana");
```

**Why this works:**
- ✅ Try 5.x first (current), fall back to 4.x
- ✅ Handles both return types (array vs single)
- ✅ Manual fallback for edge cases
- ✅ Always works, never fails silently

**From Showdown (rotating save sequence):**
```js
static SAVE_SEQUENCE = [
  { ability: "wis", label: "Wisdom", flavor: "Read your opponent..." },
  { ability: "con", label: "Constitution", flavor: "Steady your hands..." },
  { ability: "cha", label: "Charisma", flavor: "Stare them down..." },
  { ability: "wis", label: "Wisdom", flavor: "Stay composed..." },
  { ability: "dex", label: "Dexterity", flavor: "Grip your weapon..." },
];

static getSaveForRound(round) {
  const idx = ((round - 1) % this.SAVE_SEQUENCE.length);
  return this.SAVE_SEQUENCE[idx];
}
```

**Smart pattern:** Rotating challenges keep tension fresh, compatible across versions.

---

### 3. Socket Communication (Cross-Client)

**From Showdown:**
```js
class ShowdownSocket {
  static SOCKET_ID = `module.${MODULE_ID}`;
  static _handlers = {};

  static initialize() {
    game.socket.on(this.SOCKET_ID, (data) => {
      const { type, payload } = data;
      console.log(`Showdown! | Socket received: ${type}`, payload);
      this._route(type, payload);
    });
  }

  static emit(type, payload) {
    game.socket.emit(this.SOCKET_ID, { type, payload });
    this._route(type, payload); // Local echo
  }

  static _route(type, payload) {
    switch (type) {
      case "PC_DECISION":
        this._onPCDecision(payload);
        break;
      case "PROMPT_PLAYER":
        this._onPromptPlayer(payload);
        break;
      case "PHASE_CHANGE":
        _onPhaseChange(payload);
        break;
      // ...20+ event types
    }
  }

  static _onPromptPlayer(payload) {
    if (game.user.isGM) return; // Only players respond
    const { pcActorId, combatId, round } = payload;
    const actor = game.actors.get(pcActorId);
    if (!actor?.isOwner) return; // Only owner responds
    _showPlayerDecisionDialog(combatId, round);
  }

  static onPCDrawResult(callback) {
    this._handlers.onPCDrawResult = callback;
  }
}
```

**Why this pattern is excellent:**
- ✅ Centralized socket management
- ✅ Type-based routing (easy to debug)
- ✅ Permission checks (GM vs player)
- ✅ Ownership checks (only affected player responds)
- ✅ Local echo (emit + route pattern)
- ✅ Handler registration system

**Common use cases:**
- GM prompts specific player for decision
- Player sends roll result back to GM
- Broadcast visual effects to all clients
- Sync phase changes across sessions

---

### 4. State Management (Flags vs Settings)

**From Fey Circle:**
```js
class RitualState {
  static get(scene) {
    return scene?.getFlag(MODULE_ID, "ritual") ?? null;
  }

  static async set(scene, state) {
    await scene.setFlag(MODULE_ID, "ritual", state);
  }

  static async clear(scene) {
    try {
      await scene.unsetFlag(MODULE_ID, "ritual");
    } catch (e) { /* silently fail if already cleared */ }
  }

  static create(circleId, condition, participantIds) {
    const cond = CIRCLE_CONDITIONS[condition];
    return {
      circleId,
      condition,
      phase: "setup",
      currentRound: 0,
      totalRounds: cond.rounds,
      instability: cond.startInstability,
      participantIds,
      roundRolls: [],
      roundComplete: false,
      ritualComplete: false,
      complication: null
    };
  }
}

// Usage
const ritual = RitualState.create(circleId, "corrupted", [pc1.id, pc2.id]);
await RitualState.set(scene, ritual);

// Later...
const current = RitualState.get(scene);
current.currentRound++;
await RitualState.set(scene, current);
```

**Why this pattern works:**
- ✅ Scene-specific state (persists with scene)
- ✅ Null-safe retrieval
- ✅ Factory method for initial state
- ✅ Clean API (get/set/clear/create)

**From Showdown (combatant-specific nerve state):**
```js
const nerve = combatant.getFlag(MODULE_ID, "nerve") ?? {
  bonus: 0,
  isShaken: false,
  dc: null,
  steeled: false
};

// Update nerve state
nerve.bonus += 2;
nerve.dc += 2;
await combatant.setFlag(MODULE_ID, "nerve", nerve);
```

**Pattern:** Default object pattern (`?? {}`) ensures safe access even on first read.

---

### 5. Weapon Selection & Item Lookups

**From Showdown:**
```js
/**
 * Get all firearms from an actor's inventory.
 * Checks for the "Firearm" weapon property (system.properties has "fir")
 * Falls back to any ranged weapon if no firearms found.
 */
static getFirearms(actor) {
  if (!actor?.items) return [];
  const items = actor.items.contents;

  // First try: weapons with the firearm property
  let firearms = items.filter(i => {
    if (i.type !== "weapon") return false;
    const props = i.system?.properties;
    if (!props) return false;

    // dnd5e stores properties as a Set or array of strings
    if (props instanceof Set) return props.has("fir");
    if (Array.isArray(props)) return props.includes("fir");
    // Could also be an object
    if (typeof props === "object") return props.fir === true;
    return false;
  });

  // Fallback: any ranged weapon
  if (firearms.length === 0) {
    firearms = items.filter(i => {
      if (i.type !== "weapon") return false;
      const range = i.system?.range;
      const actionType = i.system?.actionType;
      return (range?.value > 0 || actionType === "rwak");
    });
  }

  return firearms;
}
```

**Why this works:**
- ✅ Handles different property storage formats (Set, Array, Object)
- ✅ Graceful fallback (firearms → ranged weapons)
- ✅ Null-safe checks (`?.` operator)
- ✅ Type-specific filtering

**Weapon attack/damage rolls:**
```js
/**
 * Roll attack using an actual weapon item.
 * Uses the weapon's native attack formula + draw advantage modifier.
 */
static async weaponAttackRoll(combatant, weapon, drawAdvantage) {
  const actor = combatant.actor;
  const rollData = actor.getRollData();

  // Get weapon attack modifiers
  const abilityMod = weapon.abilityMod ?? "dex";
  const mod = rollData.abilities?.[abilityMod]?.mod ?? 0;
  const prof = (weapon.system?.proficient !== false)
    ? (rollData.attributes?.prof ?? 0)
    : 0;
  const weaponBonus = weapon.system?.attack?.bonus ?? 0;
  const magicBonus = weapon.system?.magicalBonus ?? 0;

  // Build formula with advantage/disadvantage
  const dieFormula = drawAdvantage === "advantage" ? "2d20kh"
    : drawAdvantage === "disadvantage" ? "2d20kl"
    : "1d20";

  const bonusTotal = mod + prof + (parseInt(weaponBonus) || 0) + (parseInt(magicBonus) || 0);
  const formula = `${dieFormula} + ${bonusTotal}`;

  const roll = new Roll(formula);
  await roll.evaluate();
  const nat20 = roll.dice[0]?.results?.some(r => r.result === 20 && r.active) ?? false;

  await roll.toMessage({
    speaker: ChatMessage.getSpeaker({ actor }),
    flavor: `<div class="showdown-chat">
      <strong>🔫 ${combatant.name} fires their ${weapon.name}!</strong>
      ${drawAdvantage === "advantage" ? `<div>⚡ Faster draw — Advantage!</div>` : ""}
      ${nat20 ? `<div>🎯 NATURAL 20!</div>` : ""}
    </div>`
  });

  return { total: roll.total, nat20, roll };
}
```

**Pattern:** Use item data for modifiers, build formula dynamically, rich chat output.

---

### 6. Audio Management

**From Fey Circle:**
```js
class FCRAudio {
  static SOUNDS = {
    hum: "circle-hum.ogg",
    activate: "circle-activate.ogg",
    crack: "circle-crack.ogg",
    corrupt: "circle-corrupt.ogg",
    whisper: "whisper.ogg",
    becoming: "becoming.ogg"
  };

  static _humLoop = null;

  static async playForAll(key) {
    const src = `modules/${MODULE_ID}/sounds/${this.SOUNDS[key]}`;
    if (!game.settings.get(MODULE_ID, "enableAudio")) return;

    try {
      foundry.audio.AudioHelper.play({
        src,
        volume: 0.7,
        autoplay: true,
        loop: false
      }, true); // broadcast = true
    } catch (e) {
      console.warn(`FCR | Sound: ${key}`, e);
    }
  }

  static async startHumLoop() {
    this.stopHumLoop();
    if (!game.settings.get(MODULE_ID, "enableAudio")) return;

    try {
      this._humLoop = await game.audio.play(
        `modules/${MODULE_ID}/sounds/${this.SOUNDS.hum}`,
        { loop: true, volume: 0.3 }
      );
    } catch (e) {
      console.warn("FCR | Hum loop", e);
    }
  }

  static stopHumLoop() {
    if (this._humLoop) {
      this._humLoop.stop();
      this._humLoop = null;
    }
  }
}
```

**Pattern:**
- ✅ Centralized sound management
- ✅ Setting check (respect user preferences)
- ✅ Broadcast option (`playForAll`)
- ✅ Loop management (start/stop pattern)
- ✅ Error handling (sounds may not exist)

**Showdown playlist integration:**
```js
static async startPlaylistMusic() {
  if (!game.user.isGM) return;

  const playlistName = game.settings.get(MODULE_ID, "showdownPlaylist");
  if (!playlistName) return;

  const playlist = game.playlists.find(p => p.name === playlistName);
  if (!playlist) {
    ui.notifications.warn(`Playlist "${playlistName}" not found.`);
    return;
  }

  const songName = game.settings.get(MODULE_ID, "showdownSong");
  let sound = songName
    ? playlist.sounds.find(s => s.name === songName)
    : playlist.sounds.contents[0];

  if (!sound) {
    console.warn(`Song not found, using first track.`);
    sound = playlist.sounds.contents[0];
  }

  this._activePlaylist = playlist;
  this._activeSound = sound;

  try {
    await playlist.playSound(sound);
  } catch (err) {
    console.error("Error starting playlist music:", err);
  }
}
```

**Pattern:** User-configurable playlist/song, graceful fallback, error handling.

---

## Lessons from Production Modules

### What Makes These Modules Great

1. **Cross-version compatibility** - Work on v12 and v13 using wrapper functions
2. **Proper namespacing** - All `foundry.*` paths, no silent failures
3. **Clean architecture** - Socket, Audio, State management classes
4. **Permission-aware** - GM vs player checks everywhere
5. **Ownership checks** - Only affected actors respond to prompts
6. **Rich chat output** - Custom HTML with classes for styling
7. **Setting respect** - Check `enableAudio`, `autoCrit`, etc.
8. **Error resilience** - Try/catch, null-safe access, graceful fallbacks
9. **Commented code** - Clear JSDoc, inline explanations
10. **Modular design** - Static classes for clear responsibilities

### Common Patterns Used

| Pattern | Showdown | Fey Circle | Purpose |
|---------|----------|------------|---------|
| Socket wrapper class | ✅ | ✅ | Cross-client sync |
| Audio manager | ✅ | ✅ | Sound + playlist |
| State manager | ✅ (Combat flags) | ✅ (Scene flags) | Persistent data |
| Skill roll compat | ✅ | ✅ | dnd5e 4.x → 5.x |
| ApplicationV2 UI | ✅ (HUD, Tracker) | ✅ (Tracker) | Clean UI |
| Weapon lookups | ✅ | ❌ | Item filtering |
| Permission checks | ✅ | ✅ | GM vs player |
| Rich chat cards | ✅ | ✅ | HTML flavor |

### Code Quality Highlights

**Showdown nerve system:**
- Dynamic DC scaling (passes → +2, fails → +4)
- Comeback mechanic (recovering from shaken → +3 nerve + "steeled")
- Visual feedback (chat cards, HUD chambers filling)
- NPC hints (GM sees odds, risk level)

**Fey Circle corruption:**
- Conditional circle states (active, dormant, fractured, corrupted)
- Skill challenge with rotating checks
- Minor vs major complications
- Archfey transformation integration

Both modules **feel polished** because they:
- Provide GM tools (hints, choices)
- Give players agency (decisions matter)
- Have cinematic flair (sounds, visuals, flavor text)
- Handle edge cases (missing weapons, no default character)

---

## Adaptation Tips

When building your own module:

1. **Start with one of these as a template** - Copy the structure
2. **Use their socket pattern** - It's battle-tested
3. **Adapt their skill wrapper** - Works across versions
4. **Copy their ApplicationV2 setup** - Proper PARTS structure
5. **Borrow their audio manager** - Just change sound files
6. **Study their chat cards** - Learn HTML + class patterns
7. **Follow their error handling** - Try/catch + null-safe
8. **Keep their commenting style** - Future-you will thank you

---

**Last Updated:** Feb 2026  
**Modules Analyzed:** Showdown, Fey Circle  
**Author:** Koda (with Pro's production code as reference)  
**License:** Study freely, attribute generously
