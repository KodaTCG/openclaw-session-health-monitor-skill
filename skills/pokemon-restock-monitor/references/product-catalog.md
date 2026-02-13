# Product Catalog Format

## JSON Schema

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "type": "object",
  "properties": {
    "version": {"type": "string"},
    "last_updated": {"type": "string", "format": "date-time"},
    "products": {
      "type": "array",
      "items": {
        "type": "object",
        "properties": {
          "id": {"type": "string"},
          "name": {"type": "string"},
          "set": {"type": "string"},
          "category": {"type": "string", "enum": ["etb", "booster", "tin", "box", "sleeves", "deck", "single", "merch"]},
          "retailers": {
            "type": "array",
            "items": {
              "type": "object",
              "properties": {
                "store": {"type": "string", "enum": ["walmart", "target", "pokemoncenter"]},
                "url": {"type": "string"},
                "sku": {"type": "string"},
                "priority": {"type": "integer", "minimum": 1, "maximum": 10},
                "active": {"type": "boolean"}
              },
              "required": ["store", "url"]
            }
          },
          "msrp": {"type": "number"},
          "tracked": {"type": "boolean"}
        },
        "required": ["id", "name", "retailers"]
      }
    }
  }
}
```

## Example Product Catalog

```json
{
  "version": "1.0.0",
  "last_updated": "2026-02-11T09:00:00Z",
  "products": [
    {
      "id": "pokemon-sv8-1",
      "name": "Charizard V-UNION Box",
      "set": "Shining Fates",
      "category": "box",
      "retailers": [
        {
          "store": "pokemoncenter",
          "url": "https://www.pokemoncenter.com/products/charizard-v-union-box-8294697821",
          "sku": "8294697821",
          "priority": 10,
          "active": true
        },
        {
          "store": "target",
          "url": "https://www.target.com/p/charizard-v-union-box/-/A-12345678",
          "priority": 8,
          "active": true
        }
      ],
      "msrp": 79.99,
      "tracked": true
    },
    {
      "id": "pokemon-sv7-1",
      "name": "Pokemon TCG: Elite Trainer Box - Shining Fates",
      "set": "Shining Fates",
      "category": "etb",
      "retailers": [
        {
          "store": "walmart",
          "url": "https://www.walmart.com/ip/123456789",
          "priority": 7,
          "active": true
        },
        {
          "store": "target",
          "url": "https://www.target.com/p/12345678",
          "priority": 7,
          "active": true
        },
        {
          "store": "pokemoncenter",
          "url": "https://www.pokemoncenter.com/p/12345",
          "priority": 9,
          "active": true
        }
      ],
      "msrp": 49.99,
      "tracked": true
    }
  ]
}
```

## Category Keywords

| Category | Keywords |
|----------|----------|
| etb | elite trainer box, etb |
| booster | booster pack, booster box |
| tin | blister pack, tin box |
| box | display box, box set |
| deck | theme deck, preconstructed deck |
| single | single card, holo |
| sleeves | card sleeves, deck sleeves |
| merch | plush, collectible, apparel |

## Priority Levels

| Priority | Meaning | Use Case |
|----------|---------|----------|
| 10 | Critical | Most wanted, limited stock |
| 8-9 | High | Popular items, high demand |
| 5-7 | Medium | Standard products |
| 1-4 | Low | Backlog, niche items |