---
name: pokemon-ebay-tracker
description: Track eBay prices, sold listings, and snipe deals. Use when monitoring secondary market prices, finding underpriced cards, or getting alerts on high-margin opportunities. Generates deal alerts and Discord notifications. Optional — only active when eBay API tokens are configured.
metadata: { "openclaw": { "emoji": "🏷️" } }
---

# eBay Market Tracker

Track Pokémon TCG prices on eBay for market analysis and deal alerts.

## Quick Start

```bash
# Search active listings
curl -s "https://api.ebay.com/buy/browse/v1/item_summary/search?q=charizard+vmax&limit=10"

# Get sold listings (analytics API)
curl -s "https://api.ebay.com/buy/market_insights/v1_beta/item_summary/sold?q=charizard"
```

## Capabilities

- **Live price tracking** for active listings
- **Sold listings analysis** for market prices
- **Deal detection** (underpriced relative to market)
- **Snipe alerts** for rare underpriced listings
- **Discord notifications** for opportunities

## Deal Criteria

| Type | Discount | Action |
|------|----------|--------|
| **Hot Deal** | >25% below market | Alert immediately |
| **Snipe** | >40% below market + rare | Urgent alert with link |
| **Margin Play** | 15-25% below market | Alert for flippers |
| **Watch List** | 10-15% below market | Monitor only |

## Output Format

```json
{
  "item_id": "v1|123456789",
  "title": "Charizard VMAX 216/202 Shining Fates",
  "price": 129.99,
  "market_price": 179.99,
  "discount": 27.8,
  "condition": "Mint",
  "is_auction": true,
  "ends_in": "2h 30m",
  "seller": {
    "feedback_percent": 99.8,
    "feedback_count": 542
  },
  "deal_score": 0.85,
  "alert_type": "SNIPE"
}
```

## Integration

- **Market analysis:** Cross-references market prices
- **Discord notifier:** Sends deal alerts with link and reason

## References

- **eBay API:** See `{baseDir}/references/ebay-api.md`
- **Deal scoring:** See `{baseDir}/references/deal-scoring.md`
- **Alert templates:** See `{baseDir}/references/alert-templates.md`