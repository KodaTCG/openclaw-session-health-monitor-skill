# Discord Embed Templates

## Base Embed Structure

```javascript
const embed = {
  title: "EMOJI Title",
  content: "{{MENTIONS}}",  // Gets replaced with opt-in pings
  color: COLOR_HEX,
  fields: [
    { name: "Label", value: "Value", inline: true/false },
    // ... more fields
  ],
  footer: {
    text: "Source via skill-name"
  },
  timestamp: "ISO8601-timestamp",
  url: "optional-link-on-title"
};
```

## Alert Type Keys

| Alert Type | Key for Mentions |
|------------|------------------|
| Restock | `restock` |
| Queue | `queue` |
| Social | `social` |
| Market Signal | `market` |
| Deal/Snipe | `deal` |
| Reminder | `reminder` |

## Field Ordering (Required)

For consistency, always use this order:

1. **Store/Source** (retailer or account name)
2. **Product/Item** (what's being tracked)
3. **Price** (if available)
4. **Status/Detail** (alert-specific)
5. **Link** (always last field)

## Notification Service Usage

```javascript
// Instead of sending directly, call the notification service:
await sendDiscordAlert({
  alertType: "restock",  // Uses corresponding alert type key
  embed: embedObject,
  productInfo: { ... }
});

// Service will:
// 1. Load notification-list.json
// 2. Build mentions for opt-in users/roles
// 3. Replace {{MENTIONS}} with actual mentions
// 4. Send to webhook
```

---

## Restock Template

```json
{
  "content": "{{MENTIONS}}",
  "embeds": [{
    "title": "🎴 RESTOCK ALERT",
    "color": 5763714,
    "fields": [
      {"name": "Store", "value": "Walmart|Target|Pokémon Center", "inline": true},
      {"name": "Product", "value": "Exact product name", "inline": true},
      {"name": "Price", "value": "$XX.XX", "inline": true},
      {"name": "Link", "value": "[Buy Now](URL)", "inline": false}
    ],
    "footer": {"text": "via pokemon-restock-monitor"},
    "timestamp": "2026-02-11T09:00:00Z"
  }]
}
```

**Alert Type:** `restock`

---

## Queue Template

```json
{
  "content": "{{MENTIONS}}",
  "embeds": [{
    "title": "🚶 QUEUE ALERT",
    "color": 16776960,
    "fields": [
      {"name": "Store", "value": "Walmart|Target|Pokémon Center", "inline": true},
      {"name": "Type", "value": "Waiting Room|Checkout", "inline": true},
      {"name": "Est. Wait", "value": "X-Y minutes", "inline": true},
      {"name": "Product", "value": "Product name if available", "inline": false},
      {"name": "Link", "value": "[Join Queue](URL)", "inline": false}
    ],
    "footer": {"text": "via pokemon-queue-detector"},
    "timestamp": "2026-02-11T09:00:00Z"
  }]
}
```

**Alert Type:** `queue`

---

## Social Alert Template

```json
{
  "content": "{{MENTIONS}}",
  "embeds": [{
    "title": "🐦 NEW POST",
    "color": 5793266,
    "fields": [
      {"name": "Account", "value": "@PokemonRestocks", "inline": true},
      {"name": "Product", "value": "Parsed product name", "inline": true},
      {"name": "Time", "value": "Parsed time from tweet", "inline": true},
      {"name": "Content", "value": "Truncated tweet text", "inline": false},
      {"name": "Link", "value": "[View Tweet](URL)", "inline": false}
    ],
    "footer": {"text": "via pokemon-social-monitor"},
    "timestamp": "2026-02-11T09:00:00Z"
  }]
}
```

**Alert Type:** `social`

---

## Market Signal Template

```json
{
  "content": "{{MENTIONS}}",
  "embeds": [{
    "title": "📈 BUY SIGNAL",
    "color": 10181046,
    "fields": [
      {"name": "Card", "value": "Card name and set", "inline": true},
      {"name": "Price", "value": "$XX.XX (+/-%)", "inline": true},
      {"name": "Signal", "value": "BUY 78%", "inline": true},
      {"name": "Reason", "value": "One-sentence reason", "inline": false}
    ],
    "footer": {"text": "via pokemon-market-analysis"},
    "timestamp": "2026-02-11T09:00:00Z"
  }]
}
```

**Alert Type:** `market`

---

## eBay Deal Template

```json
{
  "content": "{{MENTIONS}}",
  "embeds": [{
    "title": "🏷️ SNIPE ALERT",
    "color": 15548997,
    "fields": [
      {"name": "Item", "value": "Title", "inline": true},
      {"name": "Price", "value": "$XX.XX (XX% off market)", "inline": true},
      {"name": "Score", "value": "0.XX (SUPER SNIPE)", "inline": true},
      {"name": "Condition", "value": "PSA 10/Mint", "inline": true},
      {"name": "Time", "value": "Xh Ym left (auction) or BIN", "inline": true},
      {"name": "Link", "value": "[View](URL)", "inline": false},
      {"name": "Why?", "value": "Concise reason for alert", "inline": false}
    ],
    "footer": {"text": "via pokemon-ebay-tracker"},
    "timestamp": "2026-02-11T09:00:00Z"
  }]
}
```

**Alert Type:** `deal`

---

## Reminder Template

```json
{
  "content": "{{MENTIONS}}",
  "embeds": [{
    "title": "⏰ REMINDER",
    "color": 5763719,
    "fields": [
      {"name": "Event", "value": "Restock drop", "inline": true},
      {"name": "Time", "value": "In 24h / In 30m", "inline": true},
      {"name": "Source", "value": "@PokemonRestocks", "inline": true},
      {"name": "Link", "value": "[Original Tweet](URL)", "inline": false}
    ],
    "footer": {"text": "Scheduled via pokemon-social-monitor"},
    "timestamp": "2026-02-11T09:00:00Z"
  }]
}
```

**Alert Type:** `reminder`

---

## Fallback: Silent Alert

If no users/roles opted in for the alert type, send without content:

```json
{
  "embeds": [{
    "title": "🎴 RESTOCK ALERT",
    "color": 5763714,
    "fields": [...],
    "timestamp": "2026-02-11T09:00:00Z"
  }]
}
```

**No `content` field = no @mentions**

---

## Best Practices

1. **Always include `{{MENTIONS}}`** placeholder in content
2. **Use inline fields** for Store, Price, etc.
3. **Use inline: false** for Link and long content
4. **Keep titles under 50 characters**
5. **Limit fields to 6 or fewer per embed**
6. **Truncate long content** with "..." if needed
7. **Always include timestamp** in ISO 8601 format
8. **If no opted-in users**, send without `content` field for silent notification