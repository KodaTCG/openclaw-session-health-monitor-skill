# Discord Webhook API

## Send Message

```
POST {webhook_url}
```

With JSON body (preferred):

```json
{
  "content": "@everyone",
  "embeds": [
    {
      "title": "🎴 RESTOCK ALERT",
      "color": 5763714,
      "fields": [
        {"name": "Store", "value": "Target", "inline": true},
        {"name": "Product", "value": "Charizard ETB", "inline": true},
        {"name": "Price", "value": "$49.99", "inline": true},
        {"name": "Link", "value": "[Buy Now](URL)", "inline": false}
      ],
      "footer": {"text": "via pokemon-restock-monitor"},
      "timestamp": "2026-02-11T09:00:00Z"
    }
  ]
}
```

---

## Embed Limits

| Property | Limit |
|----------|-------|
| Embeds per message | 10 |
| Title length | 256 characters |
| Description length | 4096 characters |
| Field name length | 256 characters |
| Field value length | 1024 characters |
| Footer text | 2048 characters |
| Total embed size | 6000 characters |

---

## Rate Limits

- 5 requests per second per webhook
- Burst limit: 30 requests per minute
- Too many requests → 429 response with `Retry-After` header

---

## Status Codes

| Code | Meaning |
|------|---------|
| 204 | Message sent (no content) |
| 400 | Bad request (check JSON) |
| 429 | Rate limited (wait Retry-After) |

---

## Example curl

```bash
curl -X POST "$DISCORD_WEBHOOK_URL" \
  -H "Content-Type: application/json" \
  -d '{
    "content": "@everyone",
    "embeds": [{
      "title": "🎴 RESTOCK ALERT",
      "color": 5763714,
      "fields": [
        {"name": "Store", "value": "Target", "inline": true},
        {"name": "Product", "value": "Shining Fates ETB", "inline": true},
        {"name": "Price", "value": "$49.99", "inline": true},
        {"name": "Link", "value": "[Buy Now](URL)", "inline": false}
      ],
      "timestamp": "2026-02-11T09:00:00Z"
    }]
  }'
```