/**
 * Foundry VTT v12/v13 Compatibility Wrappers
 * 
 * Drop-in helpers for cross-version compatibility.
 * Handles the most common breaking changes.
 * 
 * @author Koda
 * @version 1.0.0
 * @license MIT
 */

// ============================================================================
// DND5E SKILL ROLLING (v4.x → v5.x)
// ============================================================================

/**
 * Roll a skill check with compatibility across dnd5e versions.
 * 
 * @param {Actor} actor - The actor rolling
 * @param {string} shortKey - 3-letter skill key for v5.x ("arc", "nat", etc.)
 * @param {string} longKey - Full skill name for v4.x ("arcana", "nature", etc.)
 * @param {object} options - Roll options
 * @returns {Promise<number>} - Roll total
 * 
 * @example
 * const total = await rollSkillCompat(actor, "arc", "arcana");
 * console.log("Arcana check:", total);
 */
async function rollSkillCompat(actor, shortKey, longKey, options = {}) {
  try {
    // dnd5e 5.x - object syntax
    const rolls = await actor.rollSkill(
      { skill: shortKey },
      { configure: true, ...options }
    );
    return Array.isArray(rolls) ? rolls[0].total : rolls.total;
  } catch {
    try {
      // dnd5e 4.x - string syntax
      const rolls = await actor.rollSkill(longKey, { 
        chatMessage: true, 
        ...options 
      });
      return Array.isArray(rolls) ? rolls[0].total : rolls.total;
    } catch {
      // Manual fallback - system doesn't support skill rolling
      const mod = actor.system?.skills?.[longKey]?.total ?? 0;
      const roll = new Roll(`1d20 + ${mod}`);
      await roll.evaluate();
      await roll.toMessage({ 
        speaker: ChatMessage.getSpeaker({ actor }),
        flavor: `${longKey.charAt(0).toUpperCase() + longKey.slice(1)} Check`
      });
      return roll.total;
    }
  }
}

/**
 * Skill key mappings (3-letter → full name)
 */
const SKILL_KEYS = {
  arc: "arcana",
  nat: "nature",
  prf: "performance",
  rel: "religion",
  ath: "athletics",
  ste: "stealth",
  per: "perception",
  ins: "insight",
  itm: "intimidation",
  inv: "investigation",
  med: "medicine",
  his: "history",
  dec: "deception",
  acr: "acrobatics",
  ani: "animal handling",
  slt: "sleight of hand",
  sur: "survival"
};

// ============================================================================
// SCENE CONTROL BUTTONS (v12 → v13)
// ============================================================================

/**
 * Add a scene control button with cross-version compatibility.
 * 
 * @param {object} button - Button configuration
 * @param {string} button.name - Unique button identifier
 * @param {string} button.title - Button tooltip
 * @param {string} button.icon - Font Awesome class
 * @param {Function} button.onClick - Click handler
 * @param {boolean} [button.visible=true] - Visibility condition
 * 
 * @example
 * Hooks.on("getSceneControlButtons", (controls) => {
 *   addSceneControlButton(controls, {
 *     name: "myTool",
 *     title: "My Tool",
 *     icon: "fas fa-dice",
 *     onClick: () => new MyApp().render(true),
 *     visible: game.user.isGM
 *   });
 * });
 */
function addSceneControlButton(controls, button) {
  try {
    // v13 - flat array structure
    controls.push({
      name: button.name,
      title: button.title,
      icon: button.icon,
      visible: button.visible ?? true,
      button: true,
      onClick: button.onClick
    });
  } catch (e) {
    // v12 - grouped structure (fallback to token group)
    const tokenGroup = controls.find(c => c.name === "token");
    if (tokenGroup && tokenGroup.tools) {
      tokenGroup.tools.push({
        name: button.name,
        title: button.title,
        icon: button.icon,
        visible: button.visible ?? true,
        button: true,
        onClick: button.onClick
      });
    }
  }
}

// ============================================================================
// ACTOR RESOLUTION
// ============================================================================

/**
 * Get the current player's actor with fallback to owned tokens.
 * Never trust game.user.character alone!
 * 
 * @returns {Actor|null} - The player's actor, or null if none found
 * 
 * @example
 * const actor = getPlayerActor();
 * if (!actor) {
 *   ui.notifications.warn("No character found");
 *   return;
 * }
 */
function getPlayerActor() {
  return game.user.character
    ?? canvas.tokens.placeables.find(
         t => t.actor?.isOwner && t.actor?.hasPlayerOwner
       )?.actor
    ?? null;
}

/**
 * Find an actor by ID or case-insensitive name.
 * 
 * @param {string} input - Actor ID or name
 * @returns {Actor|null} - The actor, or null if not found
 * 
 * @example
 * const actor = findActor("Gandalf");  // Works with "gandalf", "GANDALF", or ID
 */
function findActor(input) {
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

// ============================================================================
// DIALOG COMPATIBILITY
// ============================================================================

/**
 * Create a simple confirm dialog with cross-version compatibility.
 * Uses legacy Dialog class (works v12-v13, will work until v16).
 * 
 * @param {string} title - Dialog title
 * @param {string} content - Dialog HTML content
 * @param {object} options - Additional options
 * @returns {Promise<boolean>} - True if confirmed, false if cancelled
 * 
 * @example
 * const confirmed = await confirmDialog(
 *   "Delete Item?",
 *   "<p>Are you sure you want to delete this item?</p>"
 * );
 * if (confirmed) {
 *   await item.delete();
 * }
 */
async function confirmDialog(title, content, options = {}) {
  return Dialog.confirm({
    title,
    content,
    yes: () => true,
    no: () => false,
    defaultYes: options.defaultYes ?? false
  });
}

/**
 * Create a form dialog with input field(s).
 * 
 * @param {string} title - Dialog title
 * @param {object} fields - Field definitions { fieldName: { label, type, value } }
 * @returns {Promise<object|null>} - Form data object, or null if cancelled
 * 
 * @example
 * const result = await formDialog("Enter Details", {
 *   name: { label: "Name", type: "text", value: "" },
 *   amount: { label: "Amount", type: "number", value: 1 }
 * });
 * if (result) {
 *   console.log("Name:", result.name);
 *   console.log("Amount:", result.amount);
 * }
 */
async function formDialog(title, fields) {
  const content = `
    <form>
      ${Object.entries(fields).map(([name, field]) => `
        <div class="form-group">
          <label>${field.label}:</label>
          <input type="${field.type || 'text'}" 
                 name="${name}" 
                 value="${field.value || ''}" />
        </div>
      `).join('')}
    </form>
  `;
  
  return Dialog.wait({
    title,
    content,
    buttons: {
      ok: {
        icon: '<i class="fas fa-check"></i>',
        label: "OK",
        callback: (html) => {
          const el = html instanceof HTMLElement ? html : html[0];
          const form = el.querySelector("form");
          const formData = new FormDataExtended(form).object;
          return formData;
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
}

// ============================================================================
// LOGGING HELPER
// ============================================================================

/**
 * Create scoped logging functions for your module.
 * 
 * @param {string} moduleId - Your module ID
 * @returns {object} - { log, warn, error } functions
 * 
 * @example
 * const { log, warn, error } = createLogger("my-module");
 * log("Module initialized");
 * warn("Deprecated function used");
 * error("Critical error:", err);
 */
function createLogger(moduleId) {
  const prefix = `[${moduleId}]`;
  return {
    log: (...args) => console.log(prefix, ...args),
    warn: (...args) => console.warn(prefix, ...args),
    error: (...args) => console.error(prefix, ...args)
  };
}

// ============================================================================
// EXPORTS
// ============================================================================

// For ES6 modules
export {
  rollSkillCompat,
  SKILL_KEYS,
  addSceneControlButton,
  getPlayerActor,
  findActor,
  confirmDialog,
  formDialog,
  createLogger
};

// For script-type modules (add to window)
if (typeof window !== "undefined") {
  window.FoundryCompat = {
    rollSkillCompat,
    SKILL_KEYS,
    addSceneControlButton,
    getPlayerActor,
    findActor,
    confirmDialog,
    formDialog,
    createLogger
  };
}
