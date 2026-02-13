# API Endpoints Reference

## Monitor Service Endpoints

### Check Single Product Stock

```
GET /api/v1/stock/check
```

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| url | string | Yes | Full product URL |
| store | string | Yes | walmart, target, or pokemoncenter |

**Response:**
```json
{
  "success": true,
  "data": {
    "in_stock": true,
    "price": 49.99,
    "product_name": "Charizard VMAX Binder Bundle",
    "url": "https://...",
    "add_to_cart_url": "https://...",
    "timestamp": "2026-02-11T09:00:00Z"
  }
}
```

### Batch Check Products

```
POST /api/v1/stock/batch
```

**Request Body:**
```json
{
  "products": [
    {"url": "...", "store": "walmart"},
    {"url": "...", "store": "target"}
  ]
}
```

### Search Products

```
GET /api/v1/products/search
```

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| q | string | Search query |
| store | string | Filter by store |
| limit | int | Max results (default 10) |

### Update Polling Schedule

```
PUT /api/v1/monitor/schedule
```

**Request Body:**
```json
{
  "retailer": "walmart",
  "mode": "hot",  // hot, warm, cold
  "interval_seconds": 35,
  "active": true
}
```

### Get Monitor Status

```
GET /api/v1/monitor/status
```

**Response:**
```json
{
  "retailers": {
    "walmart": {"mode": "hot", "interval": 35, "products_monitored": 15},
    "target": {"mode": "warm", "interval": 60, "products_monitored": 12},
    "pokemoncenter": {"mode": "cold", "interval": 300, "products_monitored": 8}
  },
  "last_check": "2026-02-11T09:00:00Z",
  "next_check": "2026-02-11T09:00:35Z"
}
```

---

## Health Check

```
GET /health
```

Returns 200 OK if monitor is running.