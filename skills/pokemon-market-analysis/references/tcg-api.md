# Pokémon TCG API Reference

## Base URL

```
https://api.pokemontcg.io/v2
```

## Authentication

```http
Authorization: Bearer [POKEMON_TCG_API_KEY]
```

## Endpoints

### Get Card

```
GET /cards/:id
```

**Example:**
```bash
curl "https://api.pokemontcg.io/v2/cards/swsh3-1" \
  -H "Authorization: Bearer $API_KEY"
```

**Response:**
```json
{
  "data": {
    "id": "swsh3-1",
    "name": "Charizard",
    "supertype": "Pokémon",
    "subtypes": ["VMAX"],
    "hp": "280",
    "types": ["Fire"],
    "evolvesFrom": "Charizard V",
    "abilities": [...],
    "attacks": [...],
    "weaknesses": [...],
    "resistances": [...],
    "set": {
      "id": "swsh3",
      "name": "Shining Fates"
    },
    "images": {
      "small": "https://...",
      "large": "https://..."
    }
  }
}
```

### Search Cards

```
GET /cards
```

**Query Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| q | string | Search query (Lucene syntax) |
| orderBy | string | price, name, set.releaseDate |
| page | int | Page number |
| pageSize | int | Results per page (max 250) |
| select | string | Comma-separated fields |

**Example:**
```bash
curl "https://api.pokemontcg.io/v2/cards?q=name:charizard&orderBy=price-desc&pageSize=10" \
  -H "Authorization: Bearer $API_KEY"
```

### Price Data

Include `prices=true` in query for pricing:

```bash
curl "https://api.pokemontcg.io/v2/cards?q=name:charizard+vmax&prices=true"
```

**Price Response:**
```json
{
  "data": [...],
  "prices": {
    "api.pokemontcg.io": {
      "updatedAt": "2026-02-11T09:00:00Z",
      "market": {
        "low": 150.00,
        "mid": 179.99,
        "high": 210.00,
        "directLow": 165.00
      },
      "prices": {
        "holofoil": {...},
        "reverseHolofoil": {...},
        "normal": {...}
      }
    }
  }
}
```

### Get Sets

```
GET /sets
```

**Example:**
```bash
curl "https://api.pokemontcg.io/v2/sets"
```

---

## Rate Limits

| Tier | Requests/Hour |
|------|---------------|
| Free | 1000 |
| Paid | 10000+ |

---

## Useful Queries

### Find cards in a set
```
q=set.id:swsh3
```

### Find by rarity
```
q=rarity:"Rare Holo VMAX"
```

### Find recent sales
```
q=updatedAt:[2026-02-01 TO 2026-02-11]
```

### Price range filter
```
price:[50 TO 100]
```