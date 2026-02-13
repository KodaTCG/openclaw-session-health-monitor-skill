#!/bin/bash
# Install Pokémon TCG Monitor dependencies

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "Installing dependencies..."
pip install -r requirements.txt

echo "Creating .env template if it doesn't exist..."
if [ ! -f .env ]; then
    cat > .env << 'EOF'
# Discord
DISCORD_WEBHOOK_URL=your_webhook_url_here
DISCORD_BOT_TOKEN=your_bot_token_here

# eBay API (optional)
EBAY_APP_ID=
EBAY_CERT_ID=
EBAY_DEV_ID=

# Pokémon TCG API (optional)
POKEMONTCG_API_KEY=
EOF
    echo "Created .env template — edit it with your actual values!"
fi

echo "Done! Run ./start.sh to start the monitor."