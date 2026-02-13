#!/usr/bin/env python3
"""
Pokemon TCG Notification Manager

Handles user opt-in/opt-out for Discord @mentions on alerts.
Users can manage their preferences via Discord commands.

Usage:
    python3 notification_manager.py --list              # Show all opted-in users
    python3 notification_manager.py --add-user @User    # Add user manually
    python3 notification_manager.py --remove-user @User # Remove user
"""

import os
import sys
import json
from datetime import datetime
from typing import Dict, List, Optional

DATA_DIR = "/home/profeeder/.openclaw/workspace/skills/pokemon-discord-notifier/data"
NOTIFICATION_FILE = f"{DATA_DIR}/notification_list.json"

def ensure_data_dir():
    os.makedirs(DATA_DIR, exist_ok=True)

def load_notifications() -> Dict:
    """Load notification preferences."""
    ensure_data_dir()
    try:
        with open(NOTIFICATION_FILE) as f:
            return json.load(f)
    except:
        return {
            "version": "1.1",
            "last_updated": datetime.now().isoformat(),
            "users": [],
            "roles": []
        }

def save_notifications(data: Dict):
    """Save notification preferences."""
    ensure_data_dir()
    data["last_updated"] = datetime.now().isoformat()
    with open(NOTIFICATION_FILE, 'w') as f:
        json.dump(data, f, indent=2)

def add_user(discord_id: str, username: str, alerts: List[str] = None) -> bool:
    """Add a user to notification list."""
    data = load_notifications()
    
    # Default to restock alerts if not specified
    if alerts is None:
        alerts = ["restock"]
    
    # Check if user already exists
    for user in data["users"]:
        if user["discord_id"] == discord_id:
            # Update existing user
            user["opted_in"] = True
            for alert in alerts:
                user["alerts"][alert] = True
            user["updated_at"] = datetime.now().isoformat()
            save_notifications(data)
            return True
    
    # Add new user
    alert_settings = {alert: True for alert in alerts}
    # Ensure all alert types exist
    for alert_type in ["restock", "queue", "social", "market", "deal"]:
        if alert_type not in alert_settings:
            alert_settings[alert_type] = False
    
    data["users"].append({
        "discord_id": discord_id,
        "username": username,
        "opted_in": True,
        "alerts": alert_settings,
        "added_at": datetime.now().isoformat(),
        "updated_at": datetime.now().isoformat()
    })
    
    save_notifications(data)
    return True

def remove_user(discord_id: str) -> bool:
    """Remove a user from notification list."""
    data = load_notifications()
    
    original_count = len(data["users"])
    data["users"] = [u for u in data["users"] if u["discord_id"] != discord_id]
    
    if len(data["users"]) < original_count:
        save_notifications(data)
        return True
    return False

def update_user_alerts(discord_id: str, alert_type: str, enabled: bool) -> bool:
    """Update specific alert preference for a user."""
    data = load_notifications()
    
    for user in data["users"]:
        if user["discord_id"] == discord_id:
            user["alerts"][alert_type] = enabled
            user["updated_at"] = datetime.now().isoformat()
            save_notifications(data)
            return True
    
    return False

def get_user_status(discord_id: str) -> Optional[Dict]:
    """Get notification status for a user."""
    data = load_notifications()
    
    for user in data["users"]:
        if user["discord_id"] == discord_id:
            return user
    
    return None

def build_mentions(alert_type: str) -> str:
    """Build Discord mention string for an alert type."""
    data = load_notifications()
    mentions = []
    
    for user in data.get("users", []):
        if user.get("opted_in") and user.get("alerts", {}).get(alert_type, False):
            mentions.append(f"<@{user['discord_id']}>")
    
    for role in data.get("roles", []):
        if role.get("alerts", {}).get(alert_type, False):
            mentions.append(f"<@&{role['role_id']}>")
    
    return " ".join(mentions)

def list_all_users():
    """Print all opted-in users."""
    data = load_notifications()
    
    print("\n📋 Pokemon TCG Notification List")
    print("=" * 50)
    print(f"Total Users: {len(data.get('users', []))}")
    print(f"Total Roles: {len(data.get('roles', []))}")
    print(f"Last Updated: {data.get('last_updated', 'Never')}")
    print()
    
    if data.get("users"):
        print("Users:")
        for user in data["users"]:
            status = "✅ Active" if user.get("opted_in") else "❌ Inactive"
            alerts = [k for k, v in user.get("alerts", {}).items() if v]
            print(f"  {status} <@{user['discord_id']}> ({user.get('username', 'Unknown')})")
            print(f"     Alerts: {', '.join(alerts) if alerts else 'None'}")
    else:
        print("No opted-in users yet.")

def parse_discord_mention(mention: str) -> Optional[str]:
    """Parse Discord mention format to get ID."""
    # Handle <@123456> or @User format
    if mention.startswith("<@") and mention.endswith(">"):
        return mention[2:-1].replace("!", "")  # Remove <@, > and potential !
    return mention

def main():
    import argparse
    parser = argparse.ArgumentParser(description="Pokemon TCG Notification Manager")
    parser.add_argument("--list", action="store_true", help="List all users")
    parser.add_argument("--add-user", metavar="@User", help="Add user (use Discord mention format)")
    parser.add_argument("--remove-user", metavar="@User", help="Remove user")
    parser.add_argument("--test-mentions", metavar="TYPE", help="Test mentions for alert type")
    args = parser.parse_args()
    
    if args.list:
        list_all_users()
        return
    
    if args.add_user:
        user_id = parse_discord_mention(args.add_user)
        if add_user(user_id, args.add_user):
            print(f"✅ Added user {args.add_user} to notifications")
        return
    
    if args.remove_user:
        user_id = parse_discord_mention(args.remove_user)
        if remove_user(user_id):
            print(f"✅ Removed user {args.remove_user} from notifications")
        else:
            print(f"⚠️ User {args.remove_user} not found")
        return
    
    if args.test_mentions:
        mentions = build_mentions(args.test_mentions)
        if mentions:
            print(f"Mentions for '{args.test_mentions}': {mentions}")
        else:
            print(f"No users opted in for '{args.test_mentions}' alerts")
        return
    
    # Default: show help
    parser.print_help()

if __name__ == "__main__":
    main()
