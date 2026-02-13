#!/bin/bash
# Check current session token usage and warn if approaching limit

THRESHOLD=150000  # Alert at 150K tokens (75% of 200K cap)

# Get current session stats (this will be called from within OpenClaw context)
echo "📊 Checking session token usage..."
echo ""
echo "Run this from OpenClaw to get real token counts:"
echo "  session_status"
echo ""
echo "⚠️ Alert threshold: ${THRESHOLD} tokens (75% of 200K cap)"
echo "📝 At 75%+: Summarize work to memory, prepare for session reset"
echo "🔴 At 90%+: Immediate session reset recommended"
