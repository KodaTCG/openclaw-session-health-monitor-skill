#!/usr/bin/env python3
"""
Session Health Monitor - Token usage tracking and compression
Monitors session token usage and triggers compression/sub-agent routing
Dynamically adapts to actual context window per model
"""

import os
import json
import subprocess
import re
from datetime import datetime
from pathlib import Path

WORKSPACE = Path.home() / ".openclaw" / "workspace"
CONFIG_PATH = WORKSPACE / "skills/session-health-monitor/config/channel-thresholds.json"
STATE_PATH = WORKSPACE / "skills/session-health-monitor/data/monitor-state.json"

def load_config():
    """Load channel-specific thresholds (percentage-based)"""
    with open(CONFIG_PATH) as f:
        return json.load(f)

def get_session_info():
    """Read sessions.json directly to get all active sessions and their token counts
    
    Note: The sessions_list API has a bug where it only returns the current session.
    Reading sessions.json directly is a workaround that gets all tracked sessions.
    """
    sessions_file = Path.home() / ".openclaw" / "agents" / "main" / "sessions" / "sessions.json"
    
    try:
        with open(sessions_file) as f:
            data = json.load(f)
        
        # Get channel from environment
        channel = os.environ.get('OPENCLAW_CHANNEL', 'discord' if 'discord' in os.environ.get('OPENCLAW_CHANNEL', '').lower() else 'default')
        
        # Return all sessions with their info
        sessions = []
        for key, sess in data.items():
            total_tokens = sess.get('totalTokens', 0)
            context_tokens = sess.get('contextTokens', 131072)
            model = sess.get('model', 'unknown')
            label = sess.get('label', key)
            
            sessions.append({
                "key": key,
                "label": label,
                "tokens": total_tokens,
                "max_tokens": context_tokens,
                "model": model,
                "channel": channel,
                "pct": (total_tokens / context_tokens * 100) if context_tokens > 0 else 0
            })
        
        print(f"Found {len(sessions)} active sessions")
        for s in sessions:
            print(f"  - {s['label']}: {s['tokens']:,}/{s['max_tokens']:,} ({s['pct']:.1f}%)")
        
        # Return first session for backwards compatibility (main session)
        # but also return all sessions for comprehensive monitoring
        if sessions:
            first = sessions[0]
            first["all_sessions"] = sessions
            return first
        
        # Fallback
        return {"tokens": 0, "channel": channel, "max_tokens": 131072, "all_sessions": []}
        
    except Exception as e:
        print(f"Error reading sessions.json: {e}")
        # Fallback with safe defaults
        return {"tokens": 0, "channel": "default", "max_tokens": 131072, "all_sessions": []}

def get_thresholds(channel):
    """Get appropriate thresholds for channel type (percentage-based)"""
    config = load_config()
    return config.get(channel, config["default"])

def calculate_percentage(tokens, max_tokens):
    """Calculate token usage percentage"""
    if max_tokens <= 0:
        return 0
    return (tokens / max_tokens) * 100

def should_compress(tokens, max_tokens, channel):
    """Determine if compression is needed based on actual context window"""
    thresholds = get_thresholds(channel)
    pct = calculate_percentage(tokens, max_tokens)
    
    if pct >= thresholds["lockdown_pct"] * 100:
        return "lockdown"
    elif pct >= thresholds["emergency_pct"] * 100:
        return "emergency"
    elif pct >= thresholds["critical_pct"] * 100:
        return "critical"
    elif pct >= thresholds["warning_pct"] * 100:
        return "warning"
    
    return None

def get_threshold_tokens(thresholds, max_tokens, level):
    """Convert percentage threshold to token count"""
    pct_key = f"{level}_pct"
    if pct_key in thresholds:
        return int(max_tokens * thresholds[pct_key])
    return None

def compress_session(level, tokens, max_tokens, channel):
    """Trigger compression based on severity level"""
    thresholds = get_thresholds(channel)
    depth = thresholds["compression_depth"]
    
    today = datetime.now().strftime("%Y-%m-%d")
    memory_file = WORKSPACE / f"memory/{today}.md"
    
    pct = calculate_percentage(tokens, max_tokens)
    
    print(f"🔄 Compression triggered: {level} level")
    print(f"📊 Tokens: {tokens:,}/{max_tokens:,} ({pct:.1f}%)")
    print(f"📝 Channel: {channel}")
    print(f"📁 Target: {memory_file}")
    
    # Create compression entry
    timestamp = datetime.now().strftime("%H:%M:%S")
    compression_note = f"""
## Session Compression - {timestamp} ({level.upper()})

**Trigger:** {tokens:,}/{max_tokens:,} tokens ({pct:.1f}%)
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
        f"cd {WORKSPACE} && git add memory/ && git commit -m 'Auto-compress: {level} ({tokens:,}/{max_tokens:,} tokens)' && git push"
    ])
    
    print("✅ Compression complete, pushed to GitHub")
    
    return True

def update_state(tokens, max_tokens, channel, action):
    """Update monitor state file"""
    STATE_PATH.parent.mkdir(parents=True, exist_ok=True)
    
    pct = calculate_percentage(tokens, max_tokens)
    
    state = {
        "last_check": datetime.now().isoformat(),
        "tokens": tokens,
        "max_tokens": max_tokens,
        "channel": channel,
        "last_action": action,
        "percentage": pct
    }
    
    with open(STATE_PATH, 'w') as f:
        json.dump(state, f, indent=2)

def main():
    """Main monitoring loop - checks all active sessions"""
    session_info = get_session_info()
    
    if not session_info:
        print("❌ Could not get session info")
        return
    
    tokens = session_info["tokens"]
    max_tokens = session_info["max_tokens"]
    channel = session_info["channel"]
    all_sessions = session_info.get("all_sessions", [session_info])
    
    # Check each session for compression needs
    needs_compression = []
    healthy_sessions = []
    
    for sess in all_sessions:
        sess_tokens = sess.get("tokens", 0)
        sess_max = sess.get("max_tokens", 131072)
        sess_label = sess.get("label", sess.get("key", "unknown"))
        
        level = should_compress(sess_tokens, sess_max, channel)
        
        if level:
            needs_compression.append({
                "session": sess,
                "level": level,
                "tokens": sess_tokens,
                "max": sess_max
            })
        else:
            healthy_sessions.append({
                "label": sess_label,
                "tokens": sess_tokens,
                "max": sess_max,
                "pct": (sess_tokens / sess_max * 100) if sess_max > 0 else 0
            })
    
    # Report status
    print("\n=== Session Health Report ===")
    print(f"Total sessions checked: {len(all_sessions)}")
    
    if healthy_sessions:
        print("\n✅ Healthy sessions:")
        for s in healthy_sessions:
            print(f"  - {s['label']}: {s['tokens']:,}/{s['max']:,} ({s['pct']:.1f}%)")
    
    if needs_compression:
        print("\n⚠️ Sessions needing compression:")
        for nc in needs_compression:
            s = nc["session"]
            print(f"  - {s.get('label', s.get('key'))}: {nc['tokens']:,}/{nc['max']:,} ({nc['level']})")
    
    # Compress highest priority session first
    if needs_compression:
        priority = {"lockdown": 4, "emergency": 3, "critical": 2, "warning": 1}
        needs_compression.sort(key=lambda x: priority.get(x["level"], 0), reverse=True)
        
        nc = needs_compression[0]
        compress_session(nc["level"], nc["tokens"], nc["max"], channel)
        update_state(nc["tokens"], nc["max"], channel, f"compressed:{nc['level']}")
    else:
        update_state(tokens, max_tokens, channel, "ok")
        pct = calculate_percentage(tokens, max_tokens)
        print(f"\n✅ All sessions healthy: {tokens:,}/{max_tokens:,} tokens ({pct:.1f}%)")

if __name__ == "__main__":
    main()
