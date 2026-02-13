#!/bin/bash
# Auto-commit workspace changes to GitHub
# Run this after memory updates or significant changes

cd /home/profeeder/.openclaw/workspace || exit 1

# Check if there are changes
if git diff --quiet && git diff --cached --quiet; then
    echo "No changes to commit"
    exit 0
fi

# Stage all changes
git add -A

# Create commit with timestamp
TIMESTAMP=$(date '+%Y-%m-%d %H:%M:%S %Z')
git commit -m "Auto-commit: ${TIMESTAMP}"

# Push to GitHub
git push origin master

echo "✅ Workspace backed up to GitHub"
