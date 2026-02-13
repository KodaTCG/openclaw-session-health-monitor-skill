# Deal Scoring Algorithm

## Score Components (0-1 scale each)

| Component | Weight | Description |
|-----------|--------|-------------|
| **Discount %** | 0.35 | How far below market price |
| **Condition** | 0.20 | Graded vs raw card |
| **Seller Rating** | 0.15 | Feedback score and count |
| **Timing** | 0.15 | Auction ending soon, best time to buy |
| **Rarity** | 0.15 | Card popularity/rare variant |

---

## Discount Scoring

```javascript
function scoreDiscount(currentPrice, marketPrice) {
  const discount = (marketPrice - currentPrice) / marketPrice;
  
  if (discount >= 0.40) return 1.0;  // 40%+ off = max score
  if (discount >= 0.25) return 0.8;
  if (discount >= 0.15) return 0.5;
  if (discount >= 0.10) return 0.3;
  return Math.max(0, discount * 3);  // Linear below 10%
}
```

---

## Condition Scoring

```javascript
function scoreCondition(condition, isGraded, grade) {
  if (isGraded) {
    if (grade >= 10) return 1.0;      // PSA 10
    if (grade >= 9) return 0.9;       // PSA 9
    if (grade >= 8) return 0.7;
    return 0.5;
  }
  
  switch (condition.toLowerCase()) {
    case 'brand new': return 0.8;
    case 'like new': return 0.7;
    case 'very good': return 0.5;
    case 'good': return 0.3;
    case 'acceptable': return 0.1;
    default: return 0.2;
  }
}
```

---

## Seller Scoring

```javascript
function scoreSeller(feedbackPercent, feedbackCount) {
  let score = 0;
  
  // Feedback percentage
  if (feedbackPercent >= 99.5) score += 0.08;
  else if (feedbackPercent >= 98) score += 0.05;
  else if (feedbackPercent >= 95) score += 0.02;
  
  // Feedback count (establishes trust)
  if (feedbackCount >= 1000) score += 0.07;
  else if (feedbackCount >= 100) score += 0.04;
  else if (feedbackCount >= 10) score += 0.02;
  
  return Math.min(score, 0.15);
}
```

---

## Timing Score

```javascript
function scoreTiming(timeLeft, isAuction) {
  if (!isAuction) return 0.0;  // No urgency for BIN
  
  if (timeLeft <= "1h") return 1.0;      // Ending soon!
  if (timeLeft <= "3h") return 0.8;
  if (timeLeft <= "6h") return 0.6;
  if (timeLeft <= "12h") return 0.4;
  if (timeLeft <= "24h") return 0.2;
  return 0.0;
}
```

---

## Rarity Score

```javascript
function scoreRarity(card, set) {
  // High-demand cards get boost
  const highDemand = ['charizard', 'pikachu', 'gengar', 'mewtwo'];
  const rarityMap = {
    'secret rare': 0.15,
    'rainbow rare': 0.15,
    'gold rare': 0.12,
    'ultra rare': 0.10,
    'rare holo': 0.05,
    'rare': 0.02
  };
  
  const name = card.toLowerCase();
  const rarity = set.rarity?.toLowerCase() || '';
  
  // First party: high-demand char
  if (highDemand.some(d => name.includes(d))) {
    return 0.15;  // Max boost
  }
  
  // Then check rarity
  for (const [key, value] of Object.entries(rarityMap)) {
    if (rarity.includes(key)) return value;
  }
  
  return 0.0;
}
```

---

## Final Score Calculation

```javascript
function calculateDealScore(item, marketPrice) {
  const total =
    scoreDiscount(item.price, marketPrice) * 0.35 +
    scoreCondition(item.condition, item.isGraded, item.grade) * 0.20 +
    scoreSeller(item.seller.feedbackPercent, item.seller.feedbackCount) * 0.15 +
    scoreTiming(item.timeLeft, item.isAuction) * 0.15 +
    scoreRarity(item.name, item.set) * 0.15;
  
  return Math.min(total, 1.0);  // Cap at 1.0
}
```

---

## Alert Thresholds

| Score | Alert Type | Notification |
|-------|------------|--------------|
| ≥0.85 | **🔥 SUPER SNIPE** | Immediate + urgent |
| ≥0.70 | **🏷️ HOT DEAL** | Immediate |
| ≥0.55 | **📦 MARGIN PLAY** | Immediate |
| ≥0.40 | **👀 WATCH** | Include in summary only |
| <0.40 | None | Skip |