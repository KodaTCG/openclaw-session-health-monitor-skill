#!/bin/bash
# Start Pokémon TCG Monitor

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR/.."

# Load environment variables
if [ -f .env ]; then
    set -a
    source .env
    set +a
fi

# Check for required webhook
if [ -z "$DISCORD_WEBHOOK_URL" ]; then
    echo "ERROR: DISCORD_WEBHOOK_URL not set!"
    echo "Set it in .env or export DISCORD_WEBHOOK_URL=<url>"
    exit 1
fi

# Run in both modes (monitor + Discord bot)
exec python3 scripts/monitor.py --mode both