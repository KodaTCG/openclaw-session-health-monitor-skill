#!/bin/bash
# Setup cron jobs for Pokemon TCG Market Analytics

CRON_DAILY='0 8 * * * export DISCORD_WEBHOOK_URL="https://discord.com/api/webhooks/1471086722535264492/mFw90Pgxsw_l7U9SLSsvEE2nPCmMtzeW9szO-6smLLhklyqaaKtLI_fri2uUHMRZ-OQU" && export BRAVE_API_KEY="BSAAscPQz-qYlDNieaL70a7zaVl_aYT" && cd /home/profeeder/.openclaw/workspace/skills/pokemon-market-report/scripts && python3 market_analytics.py >> /tmp/pokemon_daily.log 2>&1'

CRON_WEEKLY='0 9 * * 0 export DISCORD_WEBHOOK_URL="https://discord.com/api/webhooks/1471086722535264492/mFw90Pgxsw_l7U9SLSsvEE2nPCmMtzeW9szO-6smLLhklyqaaKtLI_fri2uUHMRZ-OQU" && export BRAVE_API_KEY="BSAAscPQz-qYlDNieaL70a7zaVl_aYT" && cd /home/profeeder/.openclaw/workspace/skills/pokemon-market-report/scripts && python3 market_analytics.py >> /tmp/pokemon_weekly.log 2>&1'

echo "Setting up Pokemon TCG Market Analytics cron jobs..."
echo ""

# Add to crontab
(crontab -l 2>/dev/null | grep -v "pokemon-market-report"; echo "$CRON_DAILY"; echo "$CRON_WEEKLY") | crontab -

echo "✅ Cron jobs installed!"
echo ""
echo "📅 Daily Report: Every day at 8:00 AM"
echo "📅 Weekly Report: Every Sunday at 9:00 AM"
echo ""
echo "Current crontab:"
crontab -l | grep pokemon
