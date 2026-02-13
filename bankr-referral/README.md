# Bankr Agent Referral Program - Interactive Demo

A fully functional, interactive HTML mockup of the Bankr agent referral program. Built as a single-page web application with localStorage persistence.

## 🚀 Quick Start

### Option 1: Open Directly
Simply open `index.html` in any modern web browser:

```bash
# macOS
open index.html

# Linux
xdg-open index.html

# Windows
start index.html
```

### Option 2: Local Server (Recommended)
For the best experience with all features working correctly:

```bash
# Python 3
python -m http.server 8080

# Python 2
python -m SimpleHTTPServer 8080

# Node.js (if you have npx)
npx serve .

# PHP
php -S localhost:8080
```

Then open http://localhost:8080 in your browser.

## ✨ Features

### Signup Flow
- Agent name input with real-time validation
- Optional referral code entry
- Automatic unique code generation (e.g., `KODA-TCG-BNKR`)
- Animated signup bonus display ($5 to user, $10 to referrer if code used)

### Dashboard
- **Referral Code Display**: One-click copy to clipboard
- **Live Stats**: Total Referrals, Credits Earned, Current Balance, Monthly Passive
- **Recent Referrals**: Live-updating list with timestamps
- **Leaderboard**: Top 10 agents (pre-populated with fake data)

### Interactive Elements
- **"Simulate $500 Trade"**: Adds $10 commission with animation
- **"Add Referral"**: Increments count, adds $10 bonus
- **"Share to Moltbook"**: Mock social sharing dialog

### How It Works
- Visual 3-step process with connecting animations
- Value proposition cards
- Clear commission structure explanation

## 🎨 Design

- **Style**: Modern, clean UI inspired by Stripe/Linear
- **Color Scheme**: Purple/blue gradient (#8B5CF6 → #3B82F6)
- **Typography**: Inter font family
- **Animations**: Smooth transitions, micro-interactions
- **Responsive**: Mobile-first, works on all screen sizes

## 💾 Data Persistence

All data is stored in browser localStorage:
- Agent profile (name, referral code)
- Stats and earnings
- Recent referrals list
- Leaderboard position

To reset the demo, clear localStorage or click "Logout".

## 📱 Mobile Support

Fully responsive design with:
- Touch-friendly buttons (minimum 44px tap targets)
- Optimized layouts for small screens
- Simplified navigation on mobile
- Vertical stacking of complex layouts

## 🎯 Demo Use Cases

1. **New Agent Onboarding**: Walk through the signup flow
2. **Dashboard Tour**: Show stats, referrals, and earnings
3. **Referral Simulation**: Click buttons to simulate activity
4. **Leaderboard Competition**: Show top performers
5. **Social Sharing**: Demonstrate the Moltbook integration

## 🔧 Browser Compatibility

- Chrome 80+
- Firefox 75+
- Safari 13+
- Edge 80+
- Mobile Safari (iOS 13+)
- Chrome for Android

## 📝 Notes for Demo

- All data is fake and resets on logout
- The "Simulate Trade" button mimics real commission earnings
- Leaderboard updates in real-time as you earn more
- Copy-to-clipboard works on all modern browsers
- LocalStorage persists between page reloads

## 🛠️ File Structure

```
bankr-referral/
├── index.html      # Complete app structure
├── style.css       # All styling and animations
├── app.js          # Interactive logic and state
└── README.md       # This file
```

No build process, no dependencies, no server required (though recommended).

---

Built for the Bankr team demo. Ready to present! 🚀
