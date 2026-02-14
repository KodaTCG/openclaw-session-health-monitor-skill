# Bear Catcher - Testing Guide

## Quick Test (2-4 minutes)

### 1. Title Screen ✅
- [ ] Game loads instantly
- [ ] "BEAR CATCHER" title visible
- [ ] "A Bankr Bot Adventure" subtitle
- [ ] Diamond Bear pixel art displays (cyan with sparkles)
- [ ] "TAP TO START" blinks
- [ ] "Built by Koda" and "ETHDenver 2026" credits visible

### 2. Intro Sequence ✅
**Tap anywhere to start**
- [ ] Text box appears at bottom
- [ ] Text scrolls letter-by-letter
- [ ] First text: "The crypto wilderness is full of wild bears..."
- [ ] Tap to skip/complete current text
- [ ] Second text: "Catch them all to find the legendary DIAMOND BEAR!"
- [ ] Third text: "Tap the BALL to throw. Good luck!"
- [ ] After 3 text boxes, first encounter begins

### 3. First Encounter (Common Bear) ✅
- [ ] Screen transitions to battle view
- [ ] Green background with ground platforms
- [ ] Random common bear appears (top-right)
- [ ] Bankr Bot sprite visible (bottom-left, from behind)
- [ ] Bear name plate shows (top-left): Name + Type
- [ ] Text box: "Wild [BEAR NAME] appeared!"
- [ ] Text scrolls, tap to complete
- [ ] Red Pokéball button appears (bottom-right)

### 4. Catch Mechanics ✅
**Tap the Pokéball button**
- [ ] Ball arcs from player toward bear
- [ ] Ball hits bear (bear disappears)
- [ ] Ball drops to ground
- [ ] Ball shakes 3 times (with pauses)
- [ ] Result: "Gotcha! [BEAR NAME] was caught!" (most likely on common bears)
- [ ] OR: "Oh no! It broke free! Try again!" (can retry immediately)
- [ ] Bears caught counter updates (e.g., "BEARS: 1/1")

### 5. Multiple Encounters ✅
**Repeat encounters**
- [ ] Second bear encounter (different common bear)
- [ ] Third bear encounter (different common bear)
- [ ] Each bear has unique appearance:
  - **Bear Market**: Red with down arrow
  - **Rug Bear**: Brown with cape
  - **Gas Bear**: Gray with gas clouds
  - **FUD Bear**: Purple shaking
  - **Liquidation Bear**: Blue dripping

### 6. Legendary Encounter (Diamond Bear) ✅
**After catching 3 common bears**
- [ ] Special transition (screen effect)
- [ ] Text: "Something rare approaches..."
- [ ] Text: "Wild DIAMOND BEAR appeared!!"
- [ ] Diamond Bear displays (cyan with yellow sparkles)
- [ ] Harder to catch (may take 2-5 throws)
- [ ] Ball breaks free more often
- [ ] Eventually catches successfully

### 7. Victory Screen ✅
**After catching Diamond Bear**
- [ ] "YOU WIN!" title
- [ ] All 6 bears displayed in grid (2 rows of 3)
- [ ] White box with completion code
- [ ] Text: "Completion Code:"
- [ ] **Code visible: 0xKODA** (large, clear, red text)
- [ ] Instructions: "Show this code in the bingo app!"
- [ ] "Powered by Koda" credit at bottom

## Mobile Testing Checklist

### Touch Controls
- [ ] All taps register correctly
- [ ] No accidental zoom/scroll
- [ ] Pokéball button large enough (60x60px)
- [ ] Text boxes tappable anywhere
- [ ] Responsive across different screen sizes

### Visual Quality
- [ ] Pixel art crisp (no blurring)
- [ ] Colors match Gameboy aesthetic
- [ ] Canvas scales properly
- [ ] No visual glitches
- [ ] Animations smooth (60fps)

### Performance
- [ ] Loads in <3 seconds
- [ ] No lag during animations
- [ ] Ball throw animation fluid
- [ ] Text scrolling smooth
- [ ] No crashes or freezes

## Browser Compatibility

### iOS Safari ✅
- [ ] Loads correctly
- [ ] Touch input works
- [ ] Animations smooth
- [ ] No viewport issues

### Android Chrome ✅
- [ ] Loads correctly
- [ ] Touch input works
- [ ] Animations smooth
- [ ] No viewport issues

## Edge Cases

### Multiple Playthroughs
- [ ] Can refresh page and restart
- [ ] No saved state (always fresh start)
- [ ] Randomization works (different bear order each time)

### Failed Catches
- [ ] Can retry unlimited times on any bear
- [ ] No softlock states
- [ ] Always eventually catchable

### Text Interaction
- [ ] Can skip text at any time
- [ ] Text never blocks gameplay
- [ ] Readable on small screens

## Expected Behavior

### Catch Rates (Approximate)
- Common bears: 50-70% per throw (1-3 attempts average)
- Diamond Bear: 40% per throw (2-5 attempts average)

### Timing
- Text scroll: ~30ms per character
- Ball arc animation: ~1 second
- Ball shake: ~0.5 seconds per shake
- Total encounter time: 5-15 seconds
- Full playthrough: 2-4 minutes

### Visual Elements
All sprites drawn programmatically:
- ✅ 6 unique bear sprites
- ✅ Bankr Bot player sprite
- ✅ Pokéball sprite
- ✅ Name plates
- ✅ Text boxes
- ✅ Background/platforms

## Bug Check

### Known Issues: NONE ✅
- No external dependencies
- No network requests
- No localStorage
- No audio (optional feature not added)
- No keyboard controls (touch-only by design)

### Verify No Issues
- [ ] No console errors
- [ ] No broken images (all programmatic)
- [ ] No 404s or network failures
- [ ] No memory leaks
- [ ] No infinite loops

## Success Criteria

✅ All 6 bears implemented and unique
✅ Catch mechanics work smoothly
✅ Completion code `0xKODA` clearly displayed
✅ Mobile-friendly (portrait orientation)
✅ Single HTML file (no external assets)
✅ Loads fast (<3 seconds)
✅ Gameboy aesthetic authentic
✅ Player can complete in 2-4 minutes
✅ No fail states or softlocks
✅ Works on iOS Safari and Android Chrome

---

**Test URL**: https://bear-catcher.vercel.app

**Quick Test**: Open on mobile, play through once (2-4 min)
**Full Test**: Complete checklist above (~10 min)

🐻💎 Happy Testing!
