#!/bin/bash
# Pokemon TCG Market Analytics - Cron Setup
# Run this script to install cron jobs

# Edit your crontab
crontab -e << 'EOF'
# Pokemon TCG Market Analytics - Daily Report at 8:00 AM
0 8 * * * export DISCORD_WEBHOOK_URL="https://discord.com/api/webhooks/1471086722535264492/mFw90Pgxsw_l7U9SLSsvEE2nPCmMtzeW9szO-6smLLhklyqaaKtLI_fri2uUHMRZ-OQU" && export BRAVE_API_KEY="BSAAscPQz-qYlDNieaL70a7zaVl_aYT" && cd /home/profeeder/.openclaw/workspace/skills/pokemon-market-report/scripts && python3 market_analytics.py --daily

# Pokemon TCG Market Analytics - Weekly Report at 9:00 AM Sundays
0 9 * * 0 export DISCORD_WEBHOOK_URL="https://discord.com/api/webhooks/1471086722535264492/mFw90Pgxsw_l7U9SLSsvEE2nPCmMtzeW9szO-6smLLhklyqaaKtLI_fri2uUHMRZ-OQU" && export BRAVE_API_KEY="BSAAscPQz-qYlDNieaL70a7zaVl_aYT" && cd /home/profeeder/.openclaw/workspace/skills/pokemon-market-report/scripts && python3 market_analytics.py --weekly
EOF

echo "✅ Cron jobs installed!"
echo ""
echo "Daily: Every day at 8:00 AM"
echo "Weekly: Every Sunday at 9:00 AM"
