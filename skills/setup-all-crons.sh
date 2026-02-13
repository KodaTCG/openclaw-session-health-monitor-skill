#!/bin/bash
# Pokemon TCG Suite - Master Cron Setup
# Run this to set up all automated monitoring

echo "🔧 Pokemon TCG Suite - Setting up all cron jobs..."
echo ""

# Environment variables that need to be set
ENV_EXPORTS='export DISCORD_WEBHOOK_URL="https://discord.com/api/webhooks/1471086722535264492/mFw90Pgxsw_l7U9SLSsvEE2nPCmMtzeW9szO-6smLLhklyqaaKtLI_fri2uUHMRZ-OQU"; export BRAVE_API_KEY="BSAAscPQz-qYlDNieaL70a7zaVl_aYT"'

# Script paths
REPORT_SCRIPT="/home/profeeder/.openclaw/workspace/skills/pokemon-market-report/scripts/market_analytics.py"
RESTOCK_SCRIPT="/home/profeeder/.openclaw/workspace/skills/pokemon-restock-monitor/scripts/smart_restock_monitor.py"
TWITTER_SCRIPT="/home/profeeder/.openclaw/workspace/skills/pokemon-social-monitor/scripts/twitter_monitor.py"
QUEUE_SCRIPT="/home/profeeder/.openclaw/workspace/skills/pokemon-queue-detector/scripts/queue_detector.py"

# Build cron entries
cat > /tmp/pokemon_crontab.txt << EOF
# Pokemon TCG Suite - Auto-generated $(date)
# ============================================

# 1. DAILY MARKET REPORT - 8:00 AM every day
0 8 * * * $ENV_EXPORTS && cd $(dirname $REPORT_SCRIPT) && python3 $(basename $REPORT_SCRIPT) >> /tmp/pokemon_daily_report.log 2>&1

# 2. WEEKLY MARKET REPORT - 9:00 AM every Sunday
0 9 * * 0 $ENV_EXPORTS && cd $(dirname $REPORT_SCRIPT) && python3 $(basename $REPORT_SCRIPT) --weekly >> /tmp/pokemon_weekly_report.log 2>&1

# 3. SMART RESTOCK MONITOR - Every 2 minutes (adjusts frequency internally)
*/2 * * * * $ENV_EXPORTS && cd $(dirname $RESTOCK_SCRIPT) && python3 $(basename $RESTOCK_SCRIPT) --check >> /tmp/pokemon_restock.log 2>&1

# 4. TWITTER MONITOR - Every 5 minutes
*/5 * * * * $ENV_EXPORTS && cd $(dirname $TWITTER_SCRIPT) && python3 $(basename $TWITTER_SCRIPT) --check >> /tmp/pokemon_twitter.log 2>&1

# 5. QUEUE DETECTOR - Every 3 minutes during restock hours (reduced load)
*/3 * * * * $ENV_EXPORTS && cd $(dirname $QUEUE_SCRIPT) && python3 $(basename $QUEUE_SCRIPT) --fast >> /tmp/pokemon_queue.log 2>&1

# Cleanup: Keep only last 7 days of logs
0 0 * * 0 find /tmp/pokemon_*.log -mtime +7 -delete 2>/dev/null
EOF

echo "📋 Proposed cron jobs:"
echo "======================"
cat /tmp/pokemon_crontab.txt
echo ""
echo "======================"
echo ""

# Install the cron jobs
echo "📦 Installing cron jobs..."

# Get existing crontab (excluding our pokemon entries)
crontab -l 2>/dev/null | grep -v "^# Pokemon TCG Suite" | grep -v "/pokemon-" > /tmp/existing_crontab.txt || true

# Combine existing + new
cat /tmp/existing_crontab.txt /tmp/pokemon_crontab.txt > /tmp/combined_crontab.txt

# Install
crontab /tmp/combined_crontab.txt

echo "✅ All cron jobs installed!"
echo ""
echo "📊 Summary:"
echo "  • Daily market report: 8:00 AM"
echo "  • Weekly market report: Sunday 9:00 AM"
echo "  • Restock monitoring: Every 2 min (smart frequency)"
echo "  • Twitter monitoring: Every 5 min"
echo "  • Queue detection: Every 3 min"
echo ""
echo "📁 Log files:"
echo "  • /tmp/pokemon_daily_report.log"
echo "  • /tmp/pokemon_weekly_report.log"
echo "  • /tmp/pokemon_restock.log"
echo "  • /tmp/pokemon_twitter.log"
echo "  • /tmp/pokemon_queue.log"
echo ""
echo "🔍 Current crontab:"
crontab -l | grep pokemon || echo "  (no pokemon entries found)"
echo ""
echo "✨ Setup complete! The suite will now run automatically."
echo ""
echo "To opt-in for Discord @mentions, message the bot: 'opt in restocks'"
