# Color Values

## Decimal to Hex Mapping

| Alert Type | Hex Color | Decimal | Usage |
|------------|-----------|---------|-------|
| Restock | #58F14A | 5763714 | In-stock alerts |
| Queue | #FEE75C | 16776960 | Waiting room/queue alerts |
| Social | #5865F2 | 5793266 | Twitter/X posts |
| Market Signal - BUY | #57F287 | 5763719 | Buy signals (green) |
| Market Signal - HOLD | #FEE75C | 16776960 | Hold (yellow) |
| Market Signal - AVOID | #ED4245 | 15548997 | Avoid (red) |
| Market Signal - WATCH | #5865F2 | 5793266 | Watch (blue) |
| Deal - SNIPE | #ED4245 | 15548997 | High-scoring deals (red urgency) |
| Deal - HOT | #FA9C23 | 16427747 | Good deals (orange) |
| Deal - MARGIN | #FEE75C | 16776960 | Margin plays (yellow) |
| Reminder | #5865F2 | 5793266 | Scheduled notifications |
| Error | #DA373C | 14290413 | Something went wrong |

---

## JavaScript Export

```javascript
const colors = {
  restock: 5763714,
  queue: 16776960,
  social: 5793266,
  buy: 5763719,
  hold: 16776960,
  avoid: 15548997,
  watch: 5793266,
  snipe: 15548997,
  hotDeal: 16427747,
  marginPlay: 16776960,
  reminder: 5793266,
  error: 14290413
};

// Usage
const color = colors.restock;
```

---

## CSS Variables (for preview)

```css
:root {
  --discord-restock: #58F14A;
  --discord-queue: #FEE75C;
  --discord-social: #5865F2;
  --discord-buy: #57F287;
  --discord-avoid: #ED4245;
  --discord-snipe: #ED4245;
  --discord-error: #DA373C;
}
```