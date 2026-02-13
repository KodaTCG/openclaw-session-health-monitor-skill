# Date Parsing Patterns

## Regex Patterns

```javascript
// Date formats to detect
const datePatterns = [
  // Specific dates
  /(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s+(\d{1,2})(?:st|nd|rd|th)?/i,
  /(\d{1,2})\/(\d{1,2})\/(\d{2,4})/,
  
  // Day of week
  /(mon|tue|wed|thu|fri|sat|sun)[a-z]*(?:day)?/i,
  
  // Time patterns
  /(\d{1,2})(?::(\d{2}))?\s*(am|pm)?/gi,
  
  // Relative dates
  /(?:tomorrow|today|tonight|this |next |later)/i,
  
  // Explicit releases
  /(?:drops?|releases?|available|launches?|starting)\s+(?:on\s+)?(?<date>.+)/i,
]
```

## Timezone Patterns

| Pattern | Meaning |
|---------|---------|
| "10 AM PT" | Pacific Time |
| "10 AM EST" | Eastern Time |
| "10 AM local" | User's local time |
| "10 AM" | Assume ET or store local |

## Common Phrases to Parse

| Phrase | Parsed Date | Offset |
|--------|-------------|--------|
| "tomorrow at 10AM" | Today + 1 day, 10:00 | 24h + 30m alerts |
| "tonight at 8PM" | Today, 20:00 | 24h + 30m alerts |
| "this Friday" | Next Friday, unknown time | Best estimate |
| "next Monday 9AM" | Next Monday, 09:00 | 24h + 30m alerts |
| "dropping 3/15" | March 15, 12:00 (noon default) | 24h + 30m alerts |
| "available now" | Immediate | Send now |
| "Live now!" | Immediate | Send now |
| "Coming soon" | No alert | Ignore date |

## Alert Scheduling Rules

```javascript
function scheduleAlerts(parsedDate, tweetUrl) {
  const now = new Date();
  const dropTime = parsedDate;
  
  // 24 hour reminder
  const reminder24h = new Date(dropTime - 24 * 60 * 60 * 1000);
  if (reminder24h > now) {
    cron.schedule(reminder24h, () => {
      sendDiscordAlert({
        type: "reminder_24h",
        timeUntil: "24 hours",
        link: tweetUrl
      });
    });
  }
  
  // 30 minute reminder
  const reminder30m = new Date(dropTime - 30 * 60 * 1000);
  if (reminder30m > now) {
    cron.schedule(reminder30m, () => {
      sendDiscordAlert({
        type: "reminder_30m",
        timeUntil: "30 minutes",
        link: tweetUrl
      });
    });
  }
}
```

## Fallback Behavior

| Situation | Action |
|-----------|--------|
| No date found | Forward tweet immediately, no scheduling |
| Date in past | Ignore (already happened) |
| Vague date (e.g., "this week") | Skip scheduling, note in alert |
| Date more than 7 days out | Skip scheduling (too far) |
| Unparseable date | Forward with raw text |