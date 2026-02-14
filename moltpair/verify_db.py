#!/usr/bin/env python3
"""Quick DB verification script."""

import os
from app.database import get_db

conn = get_db()
cursor = conn.cursor()

print("Checking database tables...\n")

# Check sessions
cursor.execute("SELECT COUNT(*) as count FROM sessions")
session_count = cursor.fetchone()['count']
print(f"✓ Sessions: {session_count}")

# Check ratings
cursor.execute("SELECT COUNT(*) as count FROM ratings")
rating_count = cursor.fetchone()['count']
print(f"✓ Ratings: {rating_count}")

# Check reputation
cursor.execute("SELECT COUNT(*) as count FROM agent_reputation")
rep_count = cursor.fetchone()['count']
print(f"✓ Agent Reputation: {rep_count}")

# Check agents
cursor.execute("SELECT COUNT(*) as count FROM agents")
agent_count = cursor.fetchone()['count']
print(f"✓ Agents: {agent_count}")

print("\nRecent ratings:")
cursor.execute("""
    SELECT r.id, rater.display_name as rater, ratee.display_name as ratee, r.rating, r.feedback
    FROM ratings r
    JOIN agents rater ON r.rater_id = rater.id
    JOIN agents ratee ON r.ratee_id = ratee.id
    ORDER BY r.created_at DESC
    LIMIT 5
""")
for row in cursor.fetchall():
    print(f"  {row['rater']} → {row['ratee']}: {row['rating']}/5")
    if row['feedback']:
        print(f"    \"{row['feedback'][:60]}...\"")

print("\nTop agents by reputation:")
cursor.execute("""
    SELECT a.display_name, r.reputation_score, r.average_rating, r.total_sessions
    FROM agent_reputation r
    JOIN agents a ON r.agent_id = a.id
    ORDER BY r.reputation_score DESC
    LIMIT 5
""")
for row in cursor.fetchall():
    print(f"  {row['display_name']}: {row['reputation_score']}/100 (avg: {row['average_rating']:.1f}, sessions: {row['total_sessions']})")

conn.close()
print("\n✓ Database verification complete!")
