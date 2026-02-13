# Nitter RSS Feeds Reference

## RSS Endpoints

| Account | RSS URL |
|---------|---------|
| @PokemonRestocks | `https://nitter.net/PokemonRestocks/rss` |
| @PokeTCGAlerts | `https://nitter.net/PokeTCGAlerts/rss` |

## Fetching Tweets

```bash
# Simple curl fetch
curl -s "https://nitter.net/PokemonRestocks/rss" | head -50

# Parse with xml.etree (Python)
import xml.etree.ElementTree as ET

data = requests.get("https://nitter.net/PokemonRestocks/rss")
root = ET.fromstring(data.text)

for item in root.findall('./channel/item'):
    title = item.find('title').text
    link = item.find('link').text
    pub_date = item.find('pubDate').text
    print(f"{title}\n{link}\n{pub_date}\n")
```

## RSS Structure

```xml
<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xml:base="https://nitter.net" xmlns:atom="http://www.w3.org/2005/Atom">
  <channel>
    <title>Username (Display Name)</title>
    <link>https://nitter.net/Username</link>
    <description>Tweets by Username</description>
    <atom:link href="https://nitter.net/Username/rss" rel="self" type="application/rss+xml"/>
    
    <item>
      <title>Tweet text content...</title>
      <link>https://nitter.net/Username/status/123456789012345678</link>
      <description>Full tweet with possible HTML...</description>
      <pubDate>Wed, 11 Feb 2026 09:00:00 GMT</pubDate>
      <guid isPermaLink="false">123456789012345678</guid>
    </item>
  </channel>
</rss>
```

## Nitter Instances (Failover)

If primary instance is down, try these:

```python
NITTER_INSTANCES = [
    "nitter.net",
    "nitter.privacydev.net",
    "nitter.poast.org",
    "nitter.unixfox.eu",
    "nitter.it",
    "nitter.ca",
    "nitter.wx0.de",
]

def fetch_nitter_rss(account, instance="nitter.net"):
    url = f"https://{instance}/{account}/rss"
    response = requests.get(url)
    if response.status_code == 200:
        return response.text
    return None
```

## Rate Limits

Nitter has no strict rate limits, but be respectful:
- Poll every 2-3 minutes during active hours
- Poll every 10 minutes during quiet hours

## Polling Schedule

| Time of Day | Interval | Accounts |
|-------------|----------|----------|
| 6 AM - 10 PM | Every 2 min | @PokemonRestocks, @PokeTCGAlerts |
| 10 PM - 6 AM | Every 10 min | @PokemonRestocks only |

## Tweet ID Extraction

From link: `https://nitter.net/PokemonRestocks/status/123456789012345678`

```python
# Extract status ID from link
import re

def extract_tweet_id(link):
    match = re.search(r'status/(\d+)', link)
    return match.group(1) if match else None
```