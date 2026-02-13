# Retailer Queue URLs

## Walmart

| Type | URL Pattern | Description |
|------|-------------|-------------|
| Waiting Room | `https://www.walmart.com/spa` | Main waiting room |
| Checkout Queue | `https://www.walmart.com/checkout` | Cart with queue |
| Queue API | `https://www.walmart.com/api/checkout/queue-status` | Queue status endpoint |

### Detection Flow
1. Navigate to product page
2. If redirect to `/spa` → Waiting room detected
3. After queue clears → Redirect to product or checkout
4. Checkout may have separate queue token

---

## Target

| Type | URL Pattern | Description |
|------|-------------|-------------|
| Queue Redirect | `https://www.target.com/_u/{queueId}` | Queue holding page |
| Checkout Queue | `https://www.target.com/checkout` | Checkout with queue |
| Queue Status | `https://www.target.com/api/checkout/queue` | Status endpoint |

### Detection Flow
1. Click add-to-cart
2. If redirect to `/_u/` → Queue detected
3. Queue ID in URL for tracking
4. Polls until queue clears → redirects to checkout

---

## Pokémon Center

| Type | URL Pattern | Description |
|------|-------------|-------------|
| Waiting Room | `https://www.pokemoncenter.com/queue` | Queue entry |
| Queue Page | `https://www.pokemoncenter.com/waiting-room` | Waiting page |
| Checkout Queue | `https://www.pokemoncenter.com/checkout/queue` | Checkout wait |

### Detection Flow
1. Product add-to-cart → Queue page
2. Queue refreshes every 10-15 seconds
3. Updates position and estimated wait
4. Clears when inventory allocated

---

## Queue Transition States

```
Product Page → Add to Cart → [Queue] → [Queue Clears] → Checkout → Payment → Confirmation

States:
- STATE_PRODUCT: Normal browsing
- STATE_ADD_TO_CART_QUEUED: Click triggers queue
- STATE_IN_QUEUE: Waiting room active
- STATE_QUEUE_CLEARED: Allowed through to next step
- STATE_CHECKOUT: Final purchase flow
```

## Monitoring Strategy

For each retailer, track:

1. **Initial queue detection** → Send Discord alert immediately
2. **Queue persistence** → Monitor every 30s for state change
3. **Queue cleared** → Alert with "Queue open - Go now!"
4. **Checkout success** → Optional confirmation

## API Response Examples

### Walmart Queue Status
```json
{
  "queueEnabled": true,
  "position": 245,
  "estimatedWaitMs": 180000,
  "holdoffTime": "2026-02-11T09:05:00Z"
}
```

### Target Queue Status
```json
{
  "isQueued": true,
  "queueId": "abc123",
  "position": 89,
  "estimatedWaitMinutes": 2
}
```

### Pokémon Center Queue
```json
{
  "status": "waiting",
  "position": 156,
  "waitTime": 240,
  "statusUrl": "https://..."
}
```