# Retailer-Specific Patterns

## Walmart

### Restock Behavior
- **Typical restock time:** Overnight → early morning
- **Items appear:** Around store open (7-9 AM local)
- **Hot window:** 7-9 AM local (35s polling)
- **Warm window:** 9 AM - 5 PM weekdays (60s polling)
- **Cold window:** 9 PM - 7 AM (5min polling)

### Product Page Indicators
```html
<!-- In-stock patterns -->
<div data-automation="product-availability">In stock</div>
<button data-automation="add-to-cart">Add to cart</button>

<!-- Out-of-stock patterns -->
<button disabled>Out of stock</button>
<div class="availability-status">Not available</div>
```

### URL Pattern
```
https://www.walmart.com/ip/PRODUCT-NAME/PRODUCT-ID
```

### User-Agent Suggestion
```
Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36
```

---

## Target

### Restock Behavior
- **Typical restock days:** Tuesday, Thursday, Friday (varies by location)
- **Typical restock time:** Morning hours (8 AM - 11 AM)
- **Hot window:** 8-11 AM on Tue/Thu/Fri (35s polling)
- **Warm window:** 11 AM - 6 PM weekdays (60s polling)
- **Cold window:** Evening and weekends (5min polling)

### Product Page Indicators
```html
<!-- In-stock patterns -->
<span data-automation="product-status">In Stock</span>
<button class="addToCartButton">Add to Cart</button>

<!-- Out-of-stock patterns -->
<span class="strikeLine">Out of Stock</span>
<button disabled class="soldOut">Currently unavailable</button>
```

### URL Pattern
```
https://www.target.com/p/PRODUCT-NAME/-/A-PRODUCT-ID
```

### API Endpoint (if available)
```
https://redsky.target.com/redsky_aggregations/v1/web/plp/v1/keyword?searchTERM=PRODUCT-ID
```

---

## Pokémon Center

### Restock Behavior
- **Typical restock time:** Any time, often earlier in day
- **Hot window:** 8 AM - 12 PM (35s polling)
- **Warm window:** 12 PM - 8 PM (60s polling)
- **Cold window:** 8 PM - 8 AM (5min polling)

### Product Page Indicators
```html
<!-- In-stock patterns -->
<button class="addToCartBtn">Add to Cart</button>
<span class="stockStatus">In Stock</span>

<!-- Out-of-stock patterns -->
<button class="notifyMeBtn">Notify Me</button>
<span class="stockStatus">Out of Stock</span>
<div class="restockNotice">Backorder available</div>
```

### URL Pattern
```
https://www.pokemoncenter.com/products/PRODUCT-ID/PRODUCT-NAME
```

### API Endpoint (if available)
```
https://api.pokemoncenter.com/api/v1/product/PRODUCT-ID
```

---

## Anti-Rate-Limiting Strategies

1. **Rotate User-Agent** strings periodically
2. **Cache ETag/Last-Modified** headers, only fetch if changed
3. **Implement exponential backoff** after 429 responses
4. **Distribute requests** across multiple IP addresses if possible
5. **Randomize polling intervals** within mode ranges (e.g., 30-40s instead of exactly 35s)

## Headers to Respect

```
Cache-Control: max-age=300
Retry-After: 60 (on 429)
X-RateLimit-Remaining: N
```