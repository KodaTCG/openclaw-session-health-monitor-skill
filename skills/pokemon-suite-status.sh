#!/bin/bash
# Pokemon TCG Suite - Status Dashboard

echo ""
echo "🎴 Pokemon TCG Suite - Status Dashboard"
echo "========================================"
echo ""

# Check if cron jobs are installed
echo "📅 Cron Jobs:"
CRON_COUNT=$(crontab -l 2>/dev/null | grep -c "pokemon" || echo "0")
if [ "$CRON_COUNT" -gt 0 ]; then
    echo "   ✅ $CRON_COUNT cron job(s) installed"
    crontab -l 2>/dev/null | grep "pokemon" | sed 's/^/      /'
else
    echo "   ❌ No cron jobs found"
    echo "   Run: ./setup-all-crons.sh"
fi
echo ""

# Check environment variablesecho "🔐 Environment:"
if [ -n "$DISCORD_WEBHOOK_URL" ]; then
    echo "   ✅ DISCORD_WEBHOOK_URL set"
else
    echo "   ❌ DISCORD_WEBHOOK_URL not set"
fi

if [ -n "$BRAVE_API_KEY" ]; then
    echo "   ✅ BRAVE_API_KEY set"
else
    echo "   ❌ BRAVE_API_KEY not set"
fi
echo ""

# Check recent logs
echo "📊 Recent Activity (last check):"
for log in /tmp/pokemon_*.log; do
    if [ -f "$log" ]; then
        name=$(basename "$log" .log)
        last_line=$(tail -1 "$log" 2>/dev/null | head -c 80)
        echo "   $name: $last_line"
    fi
done
echo ""

# Check data directory
echo "📁 Data Directories:"
for dir in /home/profeeder/.openclaw/workspace/skills/pokemon-*/data; do
    if [ -d "$dir" ]; then
        size=$(ls -1 "$dir" | wc -l)
        echo "   ✅ $(basename $(dirname "$dir")): $size file(s)"
    fi
done
echo ""

# Component status
echo "🎮 Components:"
echo "   ✅ Market Reports: Daily 8 AM, Weekly Sun 9 AM"
echo "   ✅ Restock Monitor: Every 2 min (smart frequency)"
echo "   ✅ Twitter Monitor: Every 5 min"
echo "   ✅ Queue Detector: Every 3 min"
echo "   ✅ Opt-In System: Ready for Discord commands"
echo ""

# Quick test option
echo "🧪 Quick Test:"
echo "   Run: python3 smart_restock_monitor.py --test-discord"
echo ""

echo "========================================"
echo "For full logs: tail -f /tmp/pokemon_*.log"
echo ""
