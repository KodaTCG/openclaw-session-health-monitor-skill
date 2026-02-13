# Signal Generation Logic

## Signal Types

| Signal | Color | Meaning |
|--------|-------|---------|
| **BUY** | 🟢 Green | Price attractive, momentum positive |
| **HOLD** | 🟡 Yellow | No clear direction, maintain position |
| **AVOID** | 🔴 Red | Overpriced, declining interest |
| **WATCH** | 🔵 Blue | New release, insufficient data |

---

## BUY Criteria (must meet at least 3)

1. **Price decreased >15%** in last 7 days
2. **30-day average** is above current price
3. **Sales volume increasing** or stable
4. **Market sentiment** positive (social mentions up)
5. **No new releases** affecting this card in next 7 days

**Confidence Score:**
- 5+ criteria met = 90%
- 4 criteria met = 75%
- 3 criteria met = 60%

---

## HOLD Criteria

1. **Price within 10%** of 30-day average
2. **Volume stable** (neither surge nor decline)
3. **No major news** expected
4. **Comparable cards** showing similar patterns

---

## AVOID Criteria (trigger on any)

1. **Price spiked >50%** in 24 hours (unlikely sustainable)
2. **Volume declining** while price rising
3. **New reprint announced** for same card
4. **Set rotation** reducing competitive viability
5. **Historical pattern** shows pullback after similar gains

---

## Technical Indicators

### Moving Averages
```javascript
const sma7 = calculateSMA(prices, 7);
const sma30 = calculateSMA(prices, 30);
const sma90 = calculateSMA(prices, 90);

// Golden cross (BUY signal)
if (sma7 > sma30 && sma30 > sma90) signal += 0.1;

// Death cross (SELL signal)  
if (sma7 < sma30 && sma30 < sma90) signal -= 0.1;
```

### RSI (Relative Strength Index)
```javascript
const rsi = calculateRSI(prices, 14);

if (rsi < 30) signal += 0.15;    // Oversold (BUY)
if (rsi > 70) signal -= 0.15;    // Overbought (AVOID)
```

### Volume Ratio
```javascript
const avgVolume = calculateAvg(volumes, 30);
const currentVolume = volumes[latest];

if (currentVolume > avgVolume * 1.5) {
  // High volume spike - significant move likely
  signal += 0.1;
}
```

---

## Sentiment Analysis

### Data Sources
- Twitter mentions (@PokemonRestocks, @PokeTCGAlerts)
- eBay sold listings count
- Reddit r/pkmntcg discussions
- Google Trends for card name

### Sentiment Scoring
```javascript
const sentiment = {
  socialMentions: calculateSocialVolume(),
  salesVelocity: calculateSalesRate(),
  trendDirection: analyzeTrend(),
  newsSentiment: analyzeNews()
};

// Normalize to -1 to +1
const overallSentiment = (
  socialMentions * 0.3 +
  salesVelocity * 0.3 +
  trendDirection * 0.2 +
  newsSentiment * 0.2
);
```

---

## Portfolio Recommendation Format

```json
{
  "portfolio": [
    {
      "card": "Charizard VMAX",
      "set": "Shining Fates",
      "quantity": 2,
      "avgCost": 165.00,
      "currentValue": 359.98,
      "gainLoss": 118.29,
      "signal": "HOLD",
      "allocation": 0.35
    }
  ],
  "summary": {
    "totalValue": 1028.45,
    "totalCost": 750.00,
    "totalGainLoss": 278.45,
    "portfolioSignal": "HOLD"
  },
  "recommendations": [
    "Consider selling 1 Charizard VMAX if price hits $200",
    "Look for buying opportunities in underpriced evolutions"
  ]
}
```