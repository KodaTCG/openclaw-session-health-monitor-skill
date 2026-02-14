# 🚀 Bull Run Rocket — Visual Design System

> *A Flappy Bird-style crypto game for ETHDenver 2026*
> 
> **Built by Koda 🐻 | Powered by Bankr**

---

## 🎨 Overview

Bull Run Rocket is a high-energy, mobile-first arcade game that merges the thrill of crypto trading with addictive one-tap gameplay. The visual identity balances **professional crypto aesthetics** with **playful arcade energy** — appealing to ETHDenver developers and degens while remaining accessible and fun.

**Design Philosophy:** "Sophisticated DeFi meets Arcade Nostalgia"

---

## 🌈 Color Palette

### Primary Colors

| Name | Hex | Usage |
|------|-----|-------|
| **Deep Space** | `#0a0a0f` | Primary background, deep void |
| **Cosmic Navy** | `#16162a` | Secondary background, UI panels |
| **Bankr Purple** | `#9d4edd` | Primary accent, Koda's rocket, power-ups |
| **Bankr Orange** | `#ff9e00` | Secondary accent, highlights, flame effects |

### Market Colors

| Name | Hex | Usage |
|------|-----|-------|
| **Bull Green** | `#00e676` | Rising candles, positive effects, bull zones |
| **Bear Red** | `#ff3d71` | Falling candles, danger warnings, bear zones |
| **Bull Glow** | `#69f0ae` | Bull candle auras, gradient accents |
| **Bear Glow** | `#ff80ab` | Bear candle auras, warning glows |

### Supporting Palette

| Name | Hex | Usage |
|------|-----|-------|
| **Chart Line** | `#2d2d44` | Background grid lines, subtle patterns |
| **Chart Grid** | `#1a1a2e` | Grid intersections, subtle depth |
| **Star Bright** | `#ffffff` | Stars, highlights, text emphasis |
| **Star Dim** | `#6c6c8a` | Distant stars, secondary text |
| **Gold Shine** | `#ffd700` | High scores, achievements, rare effects |
| **Platinum** | `#e0e0e0` | UI chrome, borders, modern elements |

### Gradient Definitions

```css
/* Background gradient - Deep space with subtle purple tint */
--bg-gradient: linear-gradient(180deg, #0a0a0f 0%, #16162a 50%, #0a0a0f 100%);

/* Game zone boundary */
--zone-bull: linear-gradient(180deg, #00e676 0%, rgba(0, 230, 118, 0.1) 100%);
--zone-bear: linear-gradient(180deg, #ff3d71 0%, rgba(255, 61, 113, 0.1) 100%);

/* Rocket flame */
--flame-core: linear-gradient(180deg, #ffffff 0%, #ff9e00 50%, #ff5722 100%);
--flame-outer: radial-gradient(ellipse at bottom, #ff9e00 0%, transparent 70%);

/* Candle glow */
--candle-bull-glow: 0 0 20px rgba(0, 230, 118, 0.6), 0 0 40px rgba(0, 230, 118, 0.3);
--candle-bear-glow: 0 0 20px rgba(255, 61, 113, 0.6), 0 0 40px rgba(255, 61, 113, 0.3);

/* Button gradients */
--btn-primary: linear-gradient(135deg, #9d4edd 0%, #7b2cbf 100%);
--btn-accent: linear-gradient(135deg, #ff9e00 0%, #ff6d00 100%);
```

---

## ✨ Visual Style

### Art Direction: "Neo-Vector with Glow"

**Style:** Modern vector art with neon-inspired glow effects and subtle gradients. Think "Crypto meets Tron meets Monument Valley."

- **Clean lines** with smooth curves
- **Soft gradients** (not flat, not overly complex)
- **Bloom/glow effects** on interactive elements
- **Subtle depth** through layering and atmospheric perspective
- **Single-color silhouettes with gradient fills**

### Background Aesthetic

**Primary Concept:** "The Blockchain Sky"

The background creates immersion into a crypto universe:

1. **Layer 1 - Deep Space:** `#0a0a0f` base with scattered stars (white dots, variable opacity)
2. **Layer 2 - Blockchain Constellation:** Faint connecting lines between stars suggesting blockchain connections
3. **Layer 3 - Chart Grid:** Subtle horizontal lines like a trading chart watermark
4. **Layer 4 - Market Zones:** 
   - Top 30%: Subtle green tint (bull zone)
   - Middle 40%: Neutral
   - Bottom 30%: Subtle red tint (bear zone)

**Parallax Effect:** Background layers scroll at different speeds creating depth.

### Character Design: Koda 🐻

**Koda's Visual Identity:**
- **Body:** Warm brown (#8b5a2b) with darker (#5c3a1e) and lighter (#a67b5b) shading
- **Expression:** Determined but friendly — eyebrows slightly furrowed in concentration
- **Rocket Backpack:** Bankr purple (#9d4edd) with chrome accents (#e0e0e0)
- **Rocket Flame:** Orange-yellow gradient with flickering animation
- **Pose:** Compact, slightly hunched (flying position), small arms tucked

**Details:**
- Simple geometric shapes (circles, rounded rectangles)
- White eyes with black pupils (cartoon style)
- Subtle motion blur/trail when moving fast
- Tiny bank notes or "paper hands" that fall off when hit (easter egg?)

**Dimensions:** 
- Hitbox: 40x40px (tight for gameplay)
- Visual: 50x55px (slightly larger for visual polish)

### Obstacle Design: Trading Candles

**Bull Candles (Rising):**
- Shape: Rectangle with rounded top (elongated upward)
- Color: `#00e676` with `#69f0ae` glow
- Wick: Thin white line extending upward
- Animation: Subtle pulse, slight upward drift
- Height: Variable (generated procedurally)

**Bear Candles (Falling):**
- Shape: Rectangle with rounded bottom (elongated downward)
- Color: `#ff3d71` with `#ff80ab` glow
- Wick: Thin white line extending downward
- Animation: Subtle pulse, slight downward drift
- Height: Variable (generated procedurally)

**Candle Details:**
- 20px width, variable height (60-200px)
- 80px gap between pairs ( gameplay corridor)
- Slight 3D bevel on edges
- Glow intensifies as player approaches

### UI Style: "Glassmorphism + Neon"

**Design Language:**
- Semi-transparent dark overlays (rgba(22, 22, 42, 0.85))
- Backdrop blur effect (8px blur)
- Thin white borders (1px) with subtle glow
- Rounded corners (16px for panels, 24px for buttons)
- Soft shadows (0 8px 32px rgba(0,0,0,0.4))

**Typography:**
- **Primary:** Inter or SF Pro Display (system-font fallback: sans-serif)
- **Score/Numbers:** Roboto Mono (fixed-width for crypto feel)
- **Weights:**
  - Headers: 700 (Bold)
  - Body: 400 (Regular)
  - Numbers: 600 (Semibold)

**Font Stack:**
```css
font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
font-family: 'Roboto Mono', 'SF Mono', Consolas, monospace; /* For numbers */
```

### Particle Effects Style

**Rocket Trail:**
- Particles emitted from rocket nozzle
- Colors: White → Orange → Fade transparent
- Size: 3px → 1px → 0
- Lifespan: 300-500ms
- Frequency: Continuous while moving

**Market Volatility:**
- Floating + and - symbols when passing candles
- Green `+` for bull candles, red `-` for bear candles
- Float upward and fade out

**Score Popups:**
- Numbers that appear at candle gap center
- Scale up then fade (animation: 0.8 → 1.2 → fade)
- Gold color (`#ffd700`) for milestones

**Crash/Explosion:**
- Radial burst of particles
- Bankr purple (`#9d4edd`) and orange (`#ff9e00`)
- Slow-motion effect on death

---

## 🎯 Mood Board

### Overall Vibe

**"The Thrill of the Trade"**

The game should evoke the adrenaline of watching a green candle pump while maintaining the lighthearted accessibility of classic arcade games. It's tense but not stressful, competitive but not punishing.

### Emotional Tone

| Moment | Emotion | Visual Cue |
|--------|---------|-----------|
| Start screen | Anticipation | Pulsing "Tap to Begin" text |
| Playing | Focused flow | Minimal UI, clean view |
| Passing candles | Satisfaction | Green `+` particles, subtle screen flash |
| Near miss | Tension | Time dilation blur |
| High score | Triumph | Gold explosion, confetti |
| Game over | Determination | "Retry" button pulses, "Your bags are safu" message |

### Reference Styles

**Primary Inspirations:**
1. **Monument Valley** - Clean geometry, soft gradients
2. **Tron Legacy** - Neon glow, grid aesthetics
3. **Crypto Twitter** - Meme culture, financial terminology, degens
4. **Flappy Bird** - Simple mechanics, addictive loop

**Visual References:**
- TradingView dark mode (chart aesthetics)
- Uniswap interface (clean, purple accents)
- Apple Arcade games (premium polish, no ads)
- Space-themed NFT art (Ether Rock, CyberKongz aesthetic)

**Color Mood:**
- Deep space purples and blues create focus
- Bright market colors (green/red) create contrast
- Orange highlights add warmth and energy

---

## 🏷️ Branding Integration

### "Built by Koda 🐻 | Powered by Bankr"

**Placement:**
- **Start Screen:** Centered below game title
- **Game Over:** Bottom of screen, above footer
- **Footer Text:** 14px, `--star-dim` color, light weight (400)

**Format:**
```
Built by Koda 🐻 | Powered by Bankr
```

**Koda Bear Emoji:** Use actual 🐻 emoji in text, but replace with stylized bear icon in premium versions

### Completion Code: 0xKODA

**Placement:**
- **Game Over Screen:** Prominently displayed in monospace font
- **High Score Achievement:** Popup with code reveal
- **Share Screen:** Included for social sharing

**Style:**
- Font: Roboto Mono, 24px, `#ff9e00` (Bankr orange)
- Background: Semi-transparent card
- Label: "Verification Code" in small text above

### Koda Character Personality Through Design

**Visual Traits:**
1. **Determined Expression:** Slight eyebrow angle, focused eyes
2. **DeFi Culture References:** 
   - Tiny "💎" diamond hands (hands made of diamonds)
   - Rocket has "HODL" subtly engraved
   - Wears a tiny "GM" cap (optional, toggleable)
3. **Bankr Integration:** Purple rocket clearly branded

**Animation Personality:**
- Idle: Gentle bobbing, blinking eyes
- Flying: Determination, slight strain
- Death: Dramatic slow-motion fall, "REKT" flash (optional)

**Easter Eggs:**
- Occasionally says "GM" or "WAGMI" in speech bubble
- Rocket smoke occasionally forms crypto symbols (Ξ, ◈, ₿)

---

## 📐 Layout Specifications

### Mobile Portrait (Primary)

**Screen:** 375×812px (iPhone X baseline), scales to all portrait sizes

**Game Area:**
- Full screen, no borders
- Safe zone: 20px from edges for UI touch targets
- Character spawn: 25% from left edge

**UI Layer:**
```
┌─────────────────────────────┐
│  [Score: 000]              │ ← Top 60px, right-aligned
│                             │
│                             │
│         [GAME]              │ ← Center 90% height
│                             │
│                             │
│  [Floor]                    │ ← Bottom 10%
│                             │
│  [Brand]  [Best: 000]       │ ← Bottom 40px
└─────────────────────────────┘
```

**Start Screen:**
- Logo: Top 20%, centered
- "Tap to Start": Middle 50%, pulsing animation
- Brand: Bottom 10%, centered

**Game Over Screen:**
- Score: Large (64px), center-top
- "Code: 0xKODA": Center, orange
- "Retry" button: Center, 200×56px
- Best score: Below retry
- Brand: Bottom

### Responsive Scaling

- Maintain aspect ratio on all devices
- Scale up UI elements by 1.2× on tablets
- Minimum touch target: 44×44px

---

## ✍️ Typography Scale

| Element | Font | Size | Weight | Color |
|---------|------|------|--------|-------|
| Game Title | Inter | 48px | 800 | `#ffffff` |
| Live Score | Roboto Mono | 64px | 700 | `#ffffff` |
| Final Score | Roboto Mono | 72px | 700 | `#9d4edd` |
| Code | Roboto Mono | 24px | 600 | `#ff9e00` |
| Buttons | Inter | 18px | 600 | `#ffffff` |
| Labels | Inter | 14px | 400 | `#6c6c8a` |
| Brand | Inter | 14px | 400 | `#6c6c8a` |

---

## 🎬 Animation Style Guide

### Timing

| Animation | Duration | Easing |
|-----------|----------|--------|
| Screen transition | 0.3s | `cubic-bezier(0.4, 0, 0.2, 1)` |
| Score count-up | 0.5s | `cubic-bezier(0, 0, 0.2, 1)` |
| Button hover | 0.15s | `ease-out` |
| Rocket flame | 0.05s loop | Linear |
| Candle pulse | 2s loop | `ease-in-out` |
| Death slow-mo | 0.5s | `cubic-bezier(0.7, 0, 0.84, 0)` |

### Effects

**Button Hover:**
```css
transform: scale(1.05);
box-shadow: 0 0 20px rgba(157, 78, 221, 0.4);
```

**Score Popup:**
```
0%: scale(0.8), opacity 0
50%: scale(1.2), opacity 1
100%: scale(1), opacity 0, translateY(-30px)
```

**Background Parallax:**
- Layer 1 (stars): 0.1x game speed
- Layer 2 (grid): 0.3x game speed  
- Layer 3 (candles): 1x game speed

---

## 🖼️ Asset Checklist

### Required Graphics

| Asset | Format | Size | Notes |
|-------|--------|------|-------|
| Koda sprite | SVG/PNG | 100×110px | @2x retina |
| Koda death | SVG/PNG | 100×110px | Explosion pose |
| Rocket flame | PNG sequence | 60×80px | 4 frames |
| Bull candle | SVG | 40×variable | Rounded top |
| Bear candle | SVG | 40×variable | Rounded bottom |
| Logo | SVG | 300×100px | Wordmark |
| Icon | SVG | 512×512px | App icon |
| Background tiles | PNG | 64×64px | Repeatable |

### CSS-Only Elements

- Particle effects (divs with gradients)
- UI panels (CSS shapes + blur)
- Score numbers (text with shadows)
- Grid lines (CSS gradients)

---

## 🎮 Implementation Notes

### Technical Constraints

- **Single HTML file:** All CSS in `<style>`, all JS in `<script>`
- **No external images:** Use base64 data URIs or SVG data URIs
- **Canvas or DOM:** Prefer DOM for UI, Canvas for game (or all Canvas)
- **Target FPS:** 60fps on mid-range mobiles
- **Size budget:** Under 500KB total including audio

### Performance Tips

- Use `will-change: transform` on moving elements
- Limit particle count to 50 max
- Use CSS animations for UI, JS animations for game loop
- Debounce resize handlers
- Implement `prefers-reduced-motion` support

---

## 🎯 Success Criteria

The design succeeds when:

1. ✅ Crypto developers immediately "get" the theme
2. ✅ Visuals feel premium, not amateur
3. ✅ Colors support both bullish and bearish runs
4. ✅ Bankr branding is present but not intrusive
5. ✅ Game reads well at a glance (mobile-first)
6. ✅ Koda is memorable and likable
7. ✅ Players want to screenshot their high score

---

## 📚 Appendix

### Color Accessibility

- All text meets WCAG AA (4.5:1 contrast minimum)
- Green/red obstacles have glow for colorblind clarity
- Score uses size + color, not color alone

### Dark Mode

- This IS dark mode. No light mode planned.

### Localization Considerations

- UI uses icons where possible
- "GM" and "WAGMI" are universal crypto slang
- Numbers remain Latin numerals

---

*Document version: 1.0*
*Created for: Bull Run Rocket — ETHDenver 2026*
*Last updated: 2026-02-14*

🐻 **GM, WAGMI** 🚀
