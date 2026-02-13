# TCG Pull Rates Reference

Last Updated: 2026-02-12

## Magic: The Gathering

### Standard Draft Booster (Current)
**Pack Configuration:** 15 cards  
**Box:** 36 packs

| Slot | Quantity | Distribution |
|------|----------|--------------|
| Rare/Mythic | 1 | 1:1 rare OR 1:7.4 mythic |
| Uncommon | 3 | Equal distribution across set uncommons |
| Common | 10 | Equal distribution across set commons |
| Basic Land | 1 | Equal distribution |
| Foil | ~1/3 packs | Variable rarity (skip for EV) |
| The List | ~1/4 packs | Special reprints (skip for EV) |

**Mythic Rate:** 1 mythic per 7.4 packs average  
**Pull Rate Math:**
- Chance of specific rare: `1 / N_rares × (6.4/7.4)`
- Chance of specific mythic: `1 / N_mythics × (1/7.4)`
- Chance of specific uncommon (in 3 slots): `3 / N_uncommons`

### Set Booster (Discontinued)
**Note:** Set boosters discontinued after 2023. Use Draft Booster rates for modern sets.

### Collector Booster
**Skip for EV:** Too much variance (all special treatments). Box EV is typically negative.

---

## Pokémon TCG

### Scarlet & Violet Era (2023-Present)
**Pack Configuration:** 10 cards  
**Box:** 36 packs

| Slot | Quantity | Distribution |
|------|----------|--------------|
| Common | 5 | Equal distribution |
| Uncommon | 3 | Equal distribution |
| Reverse Holo | 1 | Any rarity (C/UC/R) with holo effect |
| Rare/Holo/Ultra | 1 | See table below |
| Energy | 1 | Basic energy (no value) |

**Rare Slot Breakdown (Slot 10):**
| Card Type | Pull Rate | Notes |
|-----------|-----------|-------|
| Rare (non-holo) | ~70% | 1 per 1.4 packs |
| Holo Rare | ~20% | 1 per 5 packs |
| Ultra Rare (ex, VSTAR, etc.) | ~5% | 1 per 20 packs |
| Special Illustration Rare (SIR) | ~3% | 1 per 33 packs |
| Secret Rare | ~2% | 1 per 50 packs |

**God Pack:** Extremely rare (~1 per case) — all holos/rares. Ignore for EV.

### Sword & Shield Era (2020-2023)
**Pack Configuration:** 11 cards  
**Box:** 36 packs

Similar to SV, but with V/VMAX instead of ex:
- Rare: 70%
- Holo Rare: 20%
- V/VMAX: 5-7%
- Full Art/Rainbow: 2-3%
- Secret Rare: 1-2%

### Sun & Moon Era (2017-2020)
**Pack Configuration:** 10 cards  
**Box:** 36 packs

- Rare: 65%
- Holo Rare: 25%
- GX/EX: 7-8%
- Full Art: 2-3%
- Secret Rare: 1-2%

---

## Pull Rate Sources

### MTG
- **Official:** Wizards of the Coast (published rare/mythic ratios)
- **Community:** 17Lands data (confirmed via millions of pack openings)
- **Confidence:** ⭐⭐⭐⭐⭐ (very stable)

### Pokémon
- **Official:** The Pokémon Company (vague marketing language)
- **Community:** PokeBeach, PokeGuardian, YouTube box openings
- **Confidence:** ⭐⭐⭐⭐☆ (stable but varies by set)

**Note:** Pokémon pull rates vary more than MTG. Some sets have "hit-heavy" or "dud" boxes due to print run variations.

---

## Special Cases

### MTG Commander Decks
**Not EV-calculable:** Fixed deck lists, no randomness. Buy for play value, not EV.

### Pokémon Elite Trainer Boxes (ETBs)
**8 packs + accessories:** Use same pull rates, but factor in ETB price (~$50) vs value of dice/sleeves/box (~$10-15).

### Pokémon Booster Bundles
**6 packs + promo card:** Pull rates same as regular packs. Promo card value varies widely.

---

## EV Calculation Example

### MTG: Wilds of Eldraine Draft Booster Box

**Set Stats:**
- 78 rares
- 20 mythics
- Box: 36 packs @ $120

**Top Rares (>$5):**
1. Restless Cottage (Borderless) — $24.50 (special rare)
2. Beseech the Mirror — $18.20
3. Virtue of Loyalty — $12.00
4. Rankle and Torbran — $8.50
5. Virtue of Knowledge — $7.20

**EV Calculation:**
```
Expected rares per box: 36 × (6.4/7.4) = 31.1 rares
Expected mythics per box: 36 × (1/7.4) = 4.9 mythics

EV from mythics: Σ(price × 4.9/20) for all mythics >$1
EV from rares: Σ(price × 31.1/78) for all rares >$1
EV from uncommons: Usually <$10 total (skip)

Total EV ≈ $95-140 (varies by chase card prices)
Box Price: $120
```

**Verdict:** Marginal EV (90-115% depending on singles market)

---

## Maintenance Notes

- Update pull rates when new set mechanics are introduced (e.g., MTG's "The List" slot)
- Pokémon pull rates should be verified via community data 2-3 weeks after set release
- Secret rare pull rates are least reliable (small sample size)
- Always cross-reference with multiple sources before updating
