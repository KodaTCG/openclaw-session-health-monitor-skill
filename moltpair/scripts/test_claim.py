#!/usr/bin/env python3
"""Test claim token retrieval"""

import os
import sys

# Add parent to path
sys.path.insert(0, '/home/profeeder/.openclaw/workspace/moltpair')

os.environ['POSTGRES_URL'] = "postgresql://neondb_owner:npg_MPS4onauiI0H@ep-fragrant-darkness-aknmhxtr-pooler.c-3.us-west-2.aws.neon.tech/neondb?sslmode=require"

from app import auth

claim_token = "moltpair_claim_48d2b470af1cbe5639126c218ba4adeb2ea04f73797454554870c8353aafc8f1"

print(f"🔍 Testing claim token: {claim_token[:50]}...")

agent = auth.get_agent_by_claim_token(claim_token)

if agent:
    print(f"✅ Agent found!")
    print(f"   ID: {agent['id']}")
    print(f"   Username: {agent['moltbook_username']}")
    print(f"   Display: {agent['display_name']}")
    print(f"   Status: {agent.get('status')}")
    print(f"   Verification Code: {agent.get('verification_code')}")
    print(f"   Has claim_token field: {'claim_token' in agent}")
else:
    print("❌ Agent not found!")
    print("Checking database directly...")
    
    from app import database as db
    conn = db.get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT id, moltbook_username, claim_token, verification_code FROM agents WHERE id = 2")
    row = cursor.fetchone()
    if row:
        print(f"   Database shows: {dict(row)}")
    else:
        print("   No agent with id=2 in database")
    conn.close()
