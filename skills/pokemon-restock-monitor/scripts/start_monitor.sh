#!/bin/bash
# Pokemon TCG Auto Monitor - Startup Script

SCRIPT_DIR="/home/profeeder/.openclaw/workspace/skills/pokemon-restock-monitor/scripts"
PID_FILE="/tmp/pokemon_auto_monitor.pid"

# Check if already running
if [ -f "$PID_FILE" ]; then
    PID=$(cat "$PID_FILE")
    if kill -0 "$PID" 2>/dev/null; then
        echo "Auto monitor already running (PID: $PID)"
        exit 0
    fi
    rm "$PID_FILE"
fi

# Start the monitor in background
cd "$SCRIPT_DIR"
nohup python3 auto_monitor.py --daemon > /tmp/pokemon_monitor.log 2>&1 &
MONITOR_PID=$!

sleep 2
echo "$MONITOR_PID" > "$PID_FILE"

echo "Started auto monitor (PID: $MONITOR_PID)"
echo "Logs: /tmp/pokemon_monitor.log"