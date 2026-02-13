# eBay API Reference

## Authentication (OAuth 2.0)

```http
POST https://api.ebay.comidentity/v1/oauth2/token

Body:
grant_type=client_credentials&scope=https%3A%2F%2Fapi.ebay.com%2Foauth%2Fapi_scope

Headers:
Authorization: Basic [BASE64(CLIENT_ID:CLIENT_SECRET)]
```

Token expires in 2 hours — implement refresh logic.

---

## Browse API

### Search Active Listings

```
GET https://api.ebay.com/buy/browse/v1/item_summary/search
```

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| q | string | Search query |
| limit | int | Results (default 10, max 100) |
| offset | int | Pagination offset |
| sort | string | price (ascending/descending) |
| filter | string | Condition, price range |

**Example:**
```bash
curl "https://api.ebay.com/buy/browse/v1/item_summary/search?q=charizard+vmax+psa+10&filter=condition:3000&limit=20" \
  -H "Authorization: Bearer $TOKEN"
```

### Get Item Details

```
GET https://api.ebay.com/buy/browse/v1/item/{item_id}
```

---

## Analytics API

### Get Sold Listings

```
GET https://api.ebay.com/buy/market_insights/v1_beta/item_summary/sold
```

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| q | string | Search query |
| limit | int | Max 100 |
| filter | string | Sold date range |

**Example:**
```bash
curl "https://api.ebay.com/buy/market_insights/v1_beta/item_summary/sold?q=charizard+vmax" \
  -H "Authorization: Bearer $TOKEN"
```

**Response:**
```json
{
  "total": 156,
  "itemSummaries": [
    {
      "itemId": "v1|123456789",
      "title": "Charizard VMAX",
      "condition": "Used",
      "price": {
        "value": "165.00",
        "currency": "USD"
      },
      "soldDate": "2026-02-10T14:30:00Z",
      "seller": {...},
      "deliveryOptions": [...]
    }
  ]
}
```

---

## Rate Limits

| Endpoint | Calls/Day |
|----------|-----------|
| Browse Search | 5000 |
| Item Details | 10000 |
| Sold Listings | 1000 |

---

## Useful Filters

```javascript
// Condition codes
const conditions = {
  1000: "New",
  1500: "New other",
  2000: "Used",
  2500: "Very Good",
  3000: "Good",
  4000: "Acceptable"
};

// Price filter
filter=price:[50.00 TO 150.00]

// Sold within last 7 days
filter=soldDate:[2026-02-04 TO 2026-02-11]
```