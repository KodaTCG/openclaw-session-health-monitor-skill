# Queue Pattern Detection

## HTML/JavaScript Indicators

### Waiting Room Pages

```html
<!-- Walmart Waiting Room -->
<div id="waiting-room-container">
  <div class="spinner"></div>
  <p>Please wait. You'll be redirected shortly.</p>
  <span class="queue-position">Position: 245</span>
</div>

<!-- Target Queue -->
<div class="queue-overlay">
  <div class="queue-message">
    <h2>High Traffic</h2>
    <p>We're experiencing high demand. Please wait.</p>
    <div class="loading-bar"></div>
  </div>
</div>

<!-- Pokémon Center Waiting -->
<div class="waiting-room">
  <h2>Queue Wait</h2>
  <p>Due to high demand, we're holding your place in line.</p>
  <span class="wait-time">Estimated: 3-5 minutes</span>
</div>
```

### Checkout Queue Indicators

```html
<!-- Cart Locked -->
<div class="cart-lock">
  <p>Checkout is temporarily unavailable.</p>
  <p>Please try again in a few minutes.</p>
</div>

<!-- Checkout Redirect -->
<script>
  if (window.location.pathname.includes('/checkout')) {
    if (document.querySelector('.queue-overlay')) {
      // Queue detected
    }
  }
</script>
```

### URL-Based Queue Detection

```javascript
// Queue URL patterns
const queuePatterns = {
  walmart: [
    '/spa',
    '/waiting-room',
    '/queue',
    '/cart?queue=true'
  ],
  target: [
    '/_u/',
    '/queue',
    '/checkout/waiting'
  ],
  pokemoncenter: [
    '/queue',
    '/waiting-room',
    '/checkout/wait'
  ]
};

// Check if current URL is a queue
function isQueueUrl(url) {
  for (const [store, patterns] of Object.entries(queuePatterns)) {
    if (patterns.some(p => url.includes(p))) {
      return { in_queue: true, retailer: store };
    }
  }
  return { in_queue: false };
}
```

### HTTP Status Indicators

| Status | Meaning | Action |
|--------|---------|--------|
| 307/308 | Redirect to queue | Follow redirect to detect queue |
| 429 | Too Many Requests | Backoff + retry |
| 503 | Service Unavailable | Queue or downtime |

### Cookie/Header Indicators

```
// Queue detection headers
X-Walmart-Queue: true
X-Target-Queue: position=245
X-Queue-Wait-Time: 180

// Cookies set during queue
walmart_queue_token=...
target_queue_session=...
```

## Queue Duration Estimation

| Condition | Estimated Wait |
|-----------|----------------|
| Position < 100 | 1-2 minutes |
| Position 100-500 | 2-5 minutes |
| Position 500-1000 | 5-10 minutes |
| Position > 1000 | 10+ minutes |
| No position shown | 3-5 minutes |

## Alert Content

When queue detected, send Discord embed with:

```
🏪 Store: [Walmart|Target|Pokémon Center]
⏱️ Queue Type: [Waiting Room|Checkout|Fully Booked]
📦 Product: [Product Name if known]
🔗 Link: [Direct to queue]
⏳ Est. Wait: [If available]
🕐 Detected: [Timestamp]
```