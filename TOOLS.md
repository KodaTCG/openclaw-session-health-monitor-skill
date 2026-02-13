# TOOLS.md - Local Notes

Skills define _how_ tools work. This file is for _your_ specifics — the stuff that's unique to your setup.

## What Goes Here

Things like:

- Camera names and locations
- SSH hosts and aliases
- Preferred voices for TTS
- Speaker/room names
- Device nicknames
- Anything environment-specific

## Examples

```markdown
### Cameras

- living-room → Main area, 180° wide angle
- front-door → Entrance, motion-triggered

### SSH

- home-server → 192.168.1.100, user: admin

### TTS

- Preferred voice: "Nova" (warm, slightly British)
- Default speaker: Kitchen HomePod
```

## Why Separate?

Skills are shared. Your setup is yours. Keeping them apart means you can update skills without losing your notes, and share skills without leaking your infrastructure.

---

Add whatever helps you do your job. This is your cheat sheet.

---

## Pokémon TCG Market Analysis (Feb 11, 2026)

**Working Implementation:** Brave Search → eBay scraping → Bulbagarden images → Discord webhook

### Data Sources (Working)
- **Brave Search API:** `web_search` - structured market data
- **eBay Sold Listings:** `web_fetch` → parse prices from HTML
- **Card Images:** Bulbagarden Archives (most reliable)
- **Discord Webhook:** Rich embeds with CDN-hosted images

### Quick Commands

```bash
# Analyze a card
python3 /home/profeeder/.openclaw/workspace/skills/pokemon-market-analysis/scripts/market_analysis.py \
  "Cynthia's Garchomp ex" "Destined Rivals" "SIR"
```

### Discord Output (Required Format)

When responding via Discord, ALWAYS use webhook instead of plaintext:

```python
# Send to Discord webhook
requests.post(DISCORD_WEBHOOK_URL, json={"embeds": [...]})

# DON'T just print to stdout
print("Buy signal...")  # WRONG for Discord
```

### Discord Embed Format (Premium with Image)
```json
{
  "embeds": [{
    "title": "🎴 Card Name (Rarity)",
    "url": "ebay_search_link",
    "color": 10181046,
    "image": {"url": "discord_cdn_url"},
    "fields": [
      {"name": "📋 Set", "value": "Set (number)", "inline": true},
      {"name": "✨ Rarity", "value": "Rarity Type", "inline": true},
      {"name": "📊 Signal", "value": "🟢 BUY | 🟡 HOLD | 🔴 AVOID", "inline": true},
      {"name": "💰 Market Price", "value": "$XXX - $YYY (N sales)", "inline": false},
      {"name": "📈 Trend", "value": "↓ 8% (cooling)", "inline": true},
      {"name": "📊 30-Day Avg", "value": "$XX.XX", "inline": true},
      {"name": "📊 90-Day Avg", "value": "$XX.XX", "inline": true},
      {"name": "🎯 Buy Target", "value": "**Under $XXX**", "inline": false},
      {"name": "💡 Analysis", "value": "Brief market insight...", "inline": false}
    ],
    "footer": {"text": "Market Analysis • eBay Sold Listings (30d) • Feb 11, 2026"}
  }]
}
```

### Image + Embed Flow (Complete)
```python
import requests
import tempfile
import os
import json

WEBHOOK_URL = "https://discord.com/api/webhooks/..."

# Step 1: Get official card image (Bulbagarden)
img_url = "https://archives.bulbagarden.net/media/upload/f/f0/CynthiaGarchompexDestinedRivals232.jpg"

# Step 2: Download to temp file
with tempfile.NamedTemporaryFile(suffix='.jpg', delete=False) as tmp:
    r = requests.get(img_url, timeout=15)
    tmp.write(r.content)
    tmp_path = tmp.name

# Step 3: Upload to Discord CDN (returns URL)
with open(tmp_path, 'rb') as f:
    files = {'file': ('card.jpg', f, 'image/jpeg')}
    resp = requests.post(WEBHOOK_URL, files=files, timeout=30)
cdn_url = resp.json()['attachments'][0]['url']

# Step 4: Send embed with CDN image
embed = {
    "embeds": [{
        "title": "🎴 Cynthia's Garchomp ex (SIR)",
        "url": "ebay_search_link",
        "color": 10181046,
        "image": {"url": cdn_url},
        "fields": [...],
        "footer": {"text": "Source • Date"}
    }]
}
requests.post(WEBHOOK_URL, json=embed, timeout=30)

# Step 5: Cleanup
os.unlink(tmp_path)
```

### Price Analysis (eBay Sold)
```bash
# Get eBay sold data
web_fetch "https://www.ebay.com/sch/i.html?_nkw={card}&LH_SOLD=1&LH_COMPLETE=1"

# Parse → calculate stats:
# - Count, Avg, Median, Min, Max
# - 25th percentile, 75th percentile
# - Buy target (p25 × 0.95)
# - Signal (BUY/HOLD/AVOID)
```

### Card Images (Official Sources)
**Best sources in order of reliability:**
1. **Bulbagarden Archives** (most reliable, 1MB+)
   - URL: `https://archives.bulbagarden.net/media/upload/{hash}/{filename}.jpg`
   - Find via: Bulbapedia page → extract File:XXX.jpg

2. **Pokemon.com TCG Gallery** (official)
   - URL: `https://www.pokemon.com/us/pokemon-tcg/pokemon-cards/series/{set}/{num}/`

3. **eBay listings** (least reliable - may show backs)
   - Warning: Sellers post inconsistent images

**Discord requires: Download → Upload to CDN → Use CDN URL**

### Card Image Cache
Store URLs to avoid re-scraping:

```json
// card-images.json
{
  "cynthias-garchomp-ex-sir": {
    "url": "https://archives.bulbagarden.net/media/upload/f/f0/CynthiaGarchompexDestinedRivals232.jpg",
    "source": "bulbagarden",
    "downloaded_at": "2026-02-11T19:04:00Z"
  }
}
```

**Workflow:**
1. Check cache for card
2. If not cached → search → download → upload → cache
3. Future analyses → use cached URL

### Signal Logic (Feb 11, 2026)
| Signal | Criteria |
|--------|----------|
| 🟢 **BUY** | Avg < Median × 0.9 (price below median) |
| 🟡 **HOLD** | Avg within 10% of median |
| 🔴 **AVOID** | Avg > Median × 1.1 (inflated) |
| 🔵 **WATCH** | < 10 sales, limited data |

### Config Status
| Component | Status |
|-----------|--------|
| ✅ Brave API key | Configured (Feb 11, 2026) |
| ✅ Discord webhook | Working |
| ✅ eBay scraping | Working |
| ✅ Card images | Bulbagarden (most reliable) |
| ⚠️ Pokemon TCG API | Broken (timeouts) |
| ⚠️ TCGPlayer | JS-rendered (blocked) |
| ⚠️ Image cache | Not implemented |

### Skill Location
```
/home/profeeder/.openclaw/workspace/skills/pokemon-market-analysis/
├── SKILL.md              # Updated with implementation docs
└── scripts/
    └── market_analysis.py    # Working implementation
```