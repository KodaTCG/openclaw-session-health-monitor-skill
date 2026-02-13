#!/bin/bash
# Memory checkpoint: Summarize work, commit to GitHub, prevent token cap
# Called periodically or when approaching token limits

WORKSPACE="/home/profeeder/.openclaw/workspace"
TODAY=$(date '+%Y-%m-%d')
MEMORY_FILE="$WORKSPACE/memory/$TODAY.md"

cd "$WORKSPACE" || exit 1

echo "📝 Creating memory checkpoint..."

# Ensure memory directory exists
mkdir -p "$WORKSPACE/memory"

# Git commit current state
git add -A
TIMESTAMP=$(date '+%Y-%m-%d %H:%M:%S %Z')
git commit -m "Checkpoint: ${TIMESTAMP}" --allow-empty

# Push to GitHub
if git push origin master 2>&1; then
    echo "✅ Memory checkpoint saved to GitHub"
    echo "📊 Latest commit: $(git log -1 --oneline)"
else
    echo "⚠️ Failed to push to GitHub (check network/auth)"
fi

echo "💾 Memory file: $MEMORY_FILE"
