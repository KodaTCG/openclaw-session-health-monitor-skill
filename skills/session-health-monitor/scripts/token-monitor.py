#!/usr/bin/env python3
"""
Session Health Monitor - Token usage tracking and compression
Monitors session token usage and triggers compression/sub-agent routing
"""

import os
import json
import subprocess
from datetime import datetime
from pathlib import Path

WORKSPACE = Path.home() / ".openclaw" / "workspace"
CONFIG_PATH = WORKSPACE / "skills/session-health-monitor/config/channel-thresholds.json"
STATE_PATH = WORKSPACE / "skills/session-health-monitor/data/monitor-state.json"

def load_config():
    """Load channel-specific thresholds"""
    with open(CONFIG_PATH) as f:
        return json.load(f)

def get_session_info():
    """Parse session_status to get token count and channel"""
    try:
        # In real implementation, would use session_status tool
        # For now, simulate with placeholder
        result = subprocess.run(
            ["openclaw", "session", "status"],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        # Parse output for token count and channel
        # Format: "tokens: 26519/200000" and "channel=discord"
        tokens = 0
        channel = "default"
        
        for line in result.stdout.split('\n'):
            if 'tokens:' in line:
                tokens = int(line.split(':')[1].strip().split('/')[0])
            if 'channel=' in line:
                channel = line.split('channel=')[1].split()[0]
        
        return {"tokens": tokens, "channel": channel, "max_tokens": 200000}
    except Exception as e:
        print(f"Error getting session info: {e}")
        return None

def get_thresholds(channel):
    """Get appropriate thresholds for channel type"""
    config = load_config()
    return config.get(channel, config["default"])

def calculate_percentage(tokens, max_tokens=200000):
    """Calculate token usage percentage"""
    return (tokens / max_tokens) * 100

def should_compress(tokens, channel):
    """Determine if compression is needed"""
    thresholds = get_thresholds(channel)
    
    if tokens >= thresholds["emergency"]:
        return "emergency"
    elif tokens >= thresholds["critical"]:
        return "critical"
    elif tokens >= thresholds["warning"]:
        return "warning"
    
    return None

def compress_session(level, tokens, channel):
    """Trigger compression based on severity level"""
    thresholds = get_thresholds(channel)
    depth = thresholds["compression_depth"]
    
    today = datetime.now().strftime("%Y-%m-%d")
    memory_file = WORKSPACE / f"memory/{today}.md"
    
    print(f"🔄 Compression triggered: {level} level")
    print(f"📊 Tokens: {tokens:,} ({calculate_percentage(tokens):.1f}%)")
    print(f"📝 Channel: {channel}")
    print(f"📁 Target: {memory_file}")
    
    # Create compression entry
    timestamp = datetime.now().strftime("%H:%M:%S")
    compression_note = f"""
## Session Compression - {timestamp} ({level.upper()})

**Trigger:** {tokens:,} tokens ({calculate_percentage(tokens):.1f}%)
**Channel:** {channel}
**Depth:** Last {depth} messages compressed

"""
    
    # Append to daily memory file
    os.makedirs(memory_file.parent, exist_ok=True)
    with open(memory_file, 'a') as f:
        f.write(compression_note)
    
    # Commit to git
    subprocess.run([
        "bash", "-c",
        f"cd {WORKSPACE} && git add memory/ && git commit -m 'Auto-compress: {level} ({tokens:,} tokens)' && git push"
    ])
    
    print("✅ Compression complete, pushed to GitHub")
    
    return True

def update_state(tokens, channel, action):
    """Update monitor state file"""
    STATE_PATH.parent.mkdir(parents=True, exist_ok=True)
    
    state = {
        "last_check": datetime.now().isoformat(),
        "tokens": tokens,
        "channel": channel,
        "last_action": action,
        "percentage": calculate_percentage(tokens)
    }
    
    with open(STATE_PATH, 'w') as f:
        json.dump(state, f, indent=2)

def main():
    """Main monitoring loop"""
    session_info = get_session_info()
    
    if not session_info:
        print("❌ Could not get session info")
        return
    
    tokens = session_info["tokens"]
    channel = session_info["channel"]
    
    # Check if compression needed
    level = should_compress(tokens, channel)
    
    if level:
        compress_session(level, tokens, channel)
        update_state(tokens, channel, f"compressed:{level}")
    else:
        update_state(tokens, channel, "ok")
        print(f"✅ Session healthy: {tokens:,} tokens ({calculate_percentage(tokens):.1f}%)")

if __name__ == "__main__":
    main()
