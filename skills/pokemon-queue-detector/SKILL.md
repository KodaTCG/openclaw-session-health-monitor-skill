---
name: pokemon-queue-detector
description: Detect waiting room and checkout queue pages at Walmart, Target, and Pokémon Center. Use when monitoring for queue states, waiting rooms, or checkout bottlenecks during high-traffic restocks. Works with pokemon-restock-monitor to provide full coverage. Sends queue alerts via pokemon-discord-notifier.
metadata: { "openclaw": { "emoji": "🚶" } }
---

# Queue/Waiting Room Detector

Detect waiting room pages and checkout queues at Pokémon TCG retailers.

## Quick Start

```bash
# Check a specific URL for queue state
python3 scripts/queue_detector.py --check "https://www.walmart.com/spa"

# Check retailer queue URLs
python3 scripts/queue_detector.py --retailer walmart
python3 scripts/queue_detector.py --retailer target
python3 scripts/queue_detector.py --retailer pokemoncenter

# Test Discord webhook
python3 scripts/queue_detector.py --test
```

## Queue Detection Patterns

### URL Patterns (Auto-detected)
| Retailer | Queue URL Pattern |
|----------|-----------------|
| Walmart | `walmart.com/spa`, `walmart.com/_u` |
| Target | `target.com/_u`, `target.com/redirect` |
| Pokémon Center | `pokemoncenter.com/waiting`, `pokemoncenter.com/queue` |

### Keywords in Page Content
```
waiting room, queue, please wait, too many requests,
slow down, come back later, high traffic, volume,
we're holding you, please stand by, cart locked
```

### HTTP Status Codes
- **429** - Too Many Requests (rate limit, likely queue)
- **503/504** - Service Unavailable (potential queue)

## Queue Types Detected

| Type | Indicators |
|------|------------|
| **Waiting Room** | "waiting room", "please wait", "holding you" |
| **Checkout Queue** | "cart locked", "checkout unavailable" |
| **Rate Limit** | 429 status, "too many requests", "slow down" |
| **URL Pattern** | Known queue URL detected |

## Output Format

```json
{
  "in_queue": true,
  "queue_type": "waiting_room|checkout_queue|rate_limit|url_pattern_match",
  "retailer": "walmart|target|pokemoncenter",
  "url": "https://...",
  "estimated_wait": "2-5 minutes",
  "details": "Queue keyword detected: 'waiting room'"
}
```

## Integration

- **Discord notifier:** Forwards alerts via Discord webhook
- **Restock monitor:** Receives URLs to check for queue patterns
- **Monitoring:** Can be run on schedule to check known queue URLs

## File Structure

```
pokemon-queue-detector/
├── SKILL.md
├── scripts/
│   └── queue_detector.py     # Main implementation
└── references/
    ├── queue-patterns.md     # Queue detection patterns
    └── retailer-queue-urls.md
```

## Discord Embed Format

```
🚶 Queue Detected

Store: Walmart
Queue Type: Waiting Room
Est. Wait: 2-5 minutes
Details: Queue keyword detected

[Check Status](URL)
```

## Usage Examples

### Check Before Adding to Cart
```bash
# Run before attempting purchase during restock
python3 scripts/queue_detector.py --check "https://pokemoncenter.com/products/pokemon-tcg/product"
```

### Monitor During Restock Event
```bash
# Run every 30 seconds during high-traffic restocks
while true; do
    python3 scripts/queue_detector.py --retailer pokemoncenter
    sleep 30
done
```

### Include in Restock Monitor Loop
```python
# In restock monitor, check product URL before alerting
from queue_detector import detect_queue

stock_alert = check_product_page(product_url)
if stock_alert:
    queue = detect_queue(product_url)
    if queue:
        send_queue_alert(queue)  # Alert about queue, not stock
    else:
        send_restock_alert(stock_alert)
```