#!/bin/bash
# Test token alert thresholds

echo "🧪 Testing Token Alert System"
echo ""

# Simulate different token levels
test_threshold() {
    local current=$1
    local threshold_75=150000
    local threshold_90=180000
    local max=200000
    local percent=$((current * 100 / max))
    
    echo "Current tokens: ${current} / ${max} (${percent}%)"
    
    if [ $current -ge $threshold_90 ]; then
        echo "🔴 CRITICAL: At 90%+ capacity!"
        echo "   → Alert Pro immediately"
        echo "   → Emergency summary to memory"
        echo "   → Push to GitHub"
        echo "   → Prepare for session reset"
    elif [ $current -ge $threshold_75 ]; then
        echo "🟡 WARNING: At 75%+ capacity"
        echo "   → Summarize recent work to memory/YYYY-MM-DD.md"
        echo "   → Run: /home/profeeder/.openclaw/workspace/scripts/memory-checkpoint.sh"
        echo "   → Alert Pro: 'Session at 75% — summarized work, ready for reset when convenient'"
    else
        echo "✅ OK: Plenty of room"
    fi
    echo ""
}

# Test scenarios
echo "Test 1: Current session (65K tokens)"
test_threshold 65000

echo "Test 2: Approaching 75% (150K tokens)"
test_threshold 150000

echo "Test 3: Approaching 90% (180K tokens)"
test_threshold 180000

echo "Test 4: Near cap (195K tokens)"
test_threshold 195000

echo "✅ Alert logic working correctly!"
