---
name: pokemon-discord-notifier
description: Unified Discord notification system for Pokémon TCG toolset. Use this skill for ALL Discord notifications. Sends rich embeds for restocks, queue alerts, social posts, market signals, and eBay deals. Supports opt-in ping system — users opt into @mentions via Discord commands. Silent by default unless users/roles have opted in. Sends alerts with: product, store/source, price, link, timestamp.
metadata: { "openclaw": { "emoji": "🔔" } }
---

# Discord Notification System

All Pokémon TCG toolset alerts flow through this skill. Consistent formatting guaranteed with opt-in mention system.

## Quick Start

```bash
# Send silent alert (no @mention)
curl -X POST "$DISCORD_WEBHOOK_URL" \
  -H "Content-Type: application/json" \
  -d '{"embeds": [...]}'

# Send alert with opt-in mentions
curl -X POST "$DISCORD_WEBHOOK_URL" \
  -H "Content-Type: application/json" \
  -d '{
    "content": "<@123456789> <@&987654321>",
    "embeds": [...]
  }'
```

## Opt-In Ping System

Users opt into pings instead of being @mentioned by default.

### Commands

| Command | Action |
|---------|--------|
| "Add restock pings" | User wants @mentioned for restocks |
| "Add queue pings" | User wants @mentioned for queue alerts |
| "Add pokemon alerts" | User wants @mentioned for all alerts |
| "Remove restock pings" | Opt out of restock mentions |
| "Remove all pings" | Opt out of all mentions |
| "My alert preferences" | Shows user's current settings |

### Notification Storage

Stored in `{baseDir}/references/notification-list.json`:

```json
{
  "version": "1.0",
  "last_updated": "2026-02-11T09:00:00Z",
  "users": [
    {
      "discord_id": "123456789",
      "username": "User#1234",
      "opted_in": true,
      "alerts": {
        "restock": true,
        "queue": true,
        "social": false,
        "market": false,
        "deal": true
      }
    }
  ],
  "roles": [
    {
      "role_id": "987654321",
      "name": "Pokemon Restock Alerts",
      "alerts": {
        "restock": true,
        "queue": true,
        "social": false,
        "market": false,
        "deal": false
      }
    }
  ]
}
```

### Ping Building Logic

```javascript
function buildMentions(alertType, notificationList) {
  const mentions = [];
  
  // Check users
  for (const user of notificationList.users) {
    if (user.opted_in && user.alerts[alertType]) {
      mentions.push(`<@${user.discord_id}>`);
    }
  }
  
  // Check roles
  for (const role of notificationList.roles) {
    if (role.alerts[alertType]) {
      mentions.push(`<@&${role.role_id}>`);
    }
  }
  
  return mentions.join(' ');
}
```

## Alert Types

| Type | Alert Type Key | Default Ping |
|------|---------------|--------------|
| **Restock** | `restock` | No |
| **Queue** | `queue` | No |
| **Social** | `social` | No |
| **Market Signal** | `market` | No |
| **Deal/Snipe** | `deal` | No |
| **Reminder** | `reminder` | No |

## Embed Template

Every alert includes these fields:

```
🏪 Store/Source
📦 Product Name
💰 Price (if available)
🔗 Direct Link
⏰ Timestamp
📝 Reason for Alert (optional)
```

## Alert Examples

### Restock Alert
```json
{
  "content": "{{MENTIONS}}",
  "embeds": [{
    "title": "🎴 RESTOCK ALERT",
    "color": 5763714,
    "fields": [
      {"name": "Store", "value": "Target", "inline": true},
      {"name": "Product", "value": "Shining Fates Elite Trainer Box", "inline": true},
      {"name": "Price", "value": "$49.99", "inline": true},
      {"name": "Link", "value": "[Target](https://target.com/...)", "inline": false}
    ],
    "footer": {"text": "via pokemon-restock-monitor"},
    "timestamp": "2026-02-11T09:00:00Z"
  }]
}
```

### Queue Alert
```json
{
  "content": "{{MENTIONS}}",
  "embeds": [{
    "title": "🚶 QUEUE ALERT",
    "color": 16776960,
    "fields": [
      {"name": "Store", "value": "Pokémon Center", "inline": true},
      {"name": "Status", "value": "Waiting Room", "inline": true},
      {"name": "Est. Wait", "value": "2-5 minutes", "inline": true},
      {"name": "Link", "value": "[Join Queue](URL)", "inline": false}
    ],
    "footer": {"text": "via pokemon-queue-detector"},
    "timestamp": "2026-02-11T09:00:00Z"
  }]
}
```

### eBay Snipe Alert
```json
{
  "content": "{{MENTIONS}}",
  "embeds": [{
    "title": "🏷️ SNIPE ALERT",
    "color": 15548997,
    "fields": [
      {"name": "Item", "value": "Charizard VMAX PSA 10", "inline": true},
      {"name": "Price", "value": "$129.99 (28% off)", "inline": true},
      {"name": "Deal Score", "value": "0.87", "inline": true},
      {"name": "Time Left", "value": "1h 30m", "inline": true},
      {"name": "Link", "value": "[eBay](URL)", "inline": false}
    ],
    "footer": {"text": "via pokemon-ebay-tracker"},
    "timestamp": "2026-02-11T09:00:00Z"
  }]
}
```

## Color Values

| Alert Type | Hex | Decimal |
|------------|-----|---------|
| Restock | #58F14A | 5763714 |
| Queue | #FEE75C | 16776960 |
| Social | #5865F2 | 5793266 |
| Market Signal | #EB459E | 10181046 |
| Deal/Snipe | #ED4245 | 15548997 |
| Reminder | #57F287 | 5763719 |

## Integration Notes

All other skills:
1. Construct embed JSON following templates
2. Call notification service with `alertType` and `embedData`
3. Service builds mentions from notification list, sends to webhook
4. Silent alerts if no users/roles opted in for that type

## References

- **Notification list format:** See `{baseDir}/references/notification-list.json`
- **Embed templates:** See `{baseDir}/references/templates.md`
- **Webhook API:** See `{baseDir}/references/webhook-api.md`