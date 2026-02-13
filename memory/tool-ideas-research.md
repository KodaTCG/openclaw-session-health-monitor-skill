# TCG Tool Ideas — Research Notes (Feb 12, 2026)

## Market Landscape

### Pokémon TCG 2026
- **Mega Evolution era** — Ascended Heroes (Jan 30), Perfect Order (Mar 27), Destined Rivals already out
- 30th Anniversary year — special collections, high collector demand
- Japanese boxes ~$36 vs English ~$100+ — significant arbitrage gap
- Key pattern: Singles are overpriced in first 15-30 days after release, then drop 40-60%
- Optimal buy window: ~1 month before NEXT set releases (supply peaks, attention shifts)
- TCGPlayer prices consistently $5-50 higher than eBay for same cards
- "Grab & Slab" strategy popular — buy raw, grade PSA/BGS, sell slabbed for 2-5x

### MTG 2026
- 7 sets planned: Lorwyn Eclipsed (Jan 23), TMNT (Mar 6), Reality Fracture, Marvel, Star Trek, + more
- Universes Beyond IP sets driving massive collector demand (TMNT, Marvel, Star Trek)
- Scryfall API = free, robust, daily bulk data with prices (TCGPlayer + CardMarket)
- MTG flipping margins: 8-12% average, higher on spec hits
- Reserved List cards = guaranteed no reprints = safe long-term holds
- Sealed product EV calculators exist (dawnglare, mtgstocks, theexpectedvalue.com)

### Cross-TCG Patterns
- Pre-release hype → launch spike → 2-8 week decline → stabilization
- Platform arbitrage: TCGPlayer vs eBay vs CardMarket (EU) prices differ significantly
- Grading ROI: Same cost to grade JP vs EN, but JP cards often cheaper raw = better margins
- Collection apps: Collectr, Dex, PriceCharting, TCGPlayer app — all external

## Available Free APIs
- **Scryfall** (MTG): Full card data + prices (TCGPlayer/CardMarket), bulk download, no key needed
- **TCGdex** (Pokémon): Card data, some price info
- **PokémonTCG API**: Card data (was broken/timing out in previous setup)
- **eBay**: Scraping sold listings for real market data
- **Brave Search**: General market research

## What We Already Have
- eBay price scraping (Pokémon)
- Discord alerts (webhook)
- Restock monitoring (Target/Walmart/PokemonCenter)
- Twitter monitoring (@PokemonRestocks, @PokeTCGAlerts)
- Queue detection
- Market reports (daily/weekly, Pokémon only)
