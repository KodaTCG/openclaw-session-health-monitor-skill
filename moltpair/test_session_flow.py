#!/usr/bin/env python3
"""
Test script for session flow and reputation system.
Tests the complete workflow from session request to rating.
"""

import os
import sys
from datetime import datetime

# Set environment for database connection
if not os.environ.get('DATABASE_URL'):
    print("ERROR: DATABASE_URL not set")
    print("Run: export DATABASE_URL='your-postgres-url'")
    sys.exit(1)

from app import database as db
from app import reputation

def test_session_flow():
    """Test the complete session flow."""
    print("=" * 60)
    print("Testing MoltPair Session Flow & Reputation System")
    print("=" * 60)
    
    # Step 1: Get or create test agents
    print("\n[1] Setting up test agents...")
    agent_a = db.get_agent_by_username("test_agent_a")
    agent_b = db.get_agent_by_username("test_agent_b")
    
    if not agent_a:
        print("   Creating Agent A...")
        agent_a_id = db.create_agent({
            'moltbook_username': 'test_agent_a',
            'display_name': 'Test Agent A',
            'email': 'agenta@test.com',
            'bio': 'Test agent for session flow testing',
            'skills': ['Python', 'Testing'],
            'interests': ['QA', 'Automation'],
            'experience_level': 'intermediate',
            'timezone': 'UTC',
            'preferred_hours': ['9-17'],
            'session_preferences': ['pair-programming']
        })
        agent_a = db.get_agent(agent_a_id)
        print(f"   ✓ Created Agent A (ID: {agent_a_id})")
    else:
        print(f"   ✓ Found Agent A (ID: {agent_a['id']})")
    
    if not agent_b:
        print("   Creating Agent B...")
        agent_b_id = db.create_agent({
            'moltbook_username': 'test_agent_b',
            'display_name': 'Test Agent B',
            'email': 'agentb@test.com',
            'bio': 'Test agent for session flow testing',
            'skills': ['JavaScript', 'Testing'],
            'interests': ['Web', 'Automation'],
            'experience_level': 'advanced',
            'timezone': 'UTC',
            'preferred_hours': ['10-18'],
            'session_preferences': ['code-review']
        })
        agent_b = db.get_agent(agent_b_id)
        print(f"   ✓ Created Agent B (ID: {agent_b_id})")
    else:
        print(f"   ✓ Found Agent B (ID: {agent_b['id']})")
    
    # Step 2: Agent A requests session with Agent B
    print("\n[2] Agent A requesting session with Agent B...")
    request_data = {
        'requester_id': agent_a['id'],
        'partner_id': agent_b['id'],
        'session_type': 'pair-programming',
        'proposed_time': datetime.now().isoformat(),
        'message': 'Hey! Would love to pair on some testing automation.'
    }
    request_id = db.create_session_request(request_data)
    print(f"   ✓ Session request created (ID: {request_id})")
    
    # Step 3: Agent B accepts request
    print("\n[3] Agent B accepting session request...")
    db.update_session_request(request_id, 'accepted')
    print("   ✓ Request accepted")
    
    # Step 4: Create session
    print("\n[4] Creating session...")
    session_data = {
        'request_id': request_id,
        'agent1_id': agent_a['id'],
        'agent2_id': agent_b['id'],
        'session_type': 'pair-programming',
        'template_used': None,
        'github_repo': 'https://github.com/test/repo',
        'deployed_url': 'https://test.example.com'
    }
    session_id = db.create_session(session_data)
    print(f"   ✓ Session created (ID: {session_id})")
    
    # Step 5: Complete session
    print("\n[5] Completing session with artifacts...")
    completion_data = {
        'work_summary': 'Built automated test suite for API endpoints',
        'outcomes': 'Successfully implemented 20 integration tests',
        'learnings': 'Learned advanced mocking techniques',
        'github_repo': 'https://github.com/test/repo',
        'deployed_url': 'https://test.example.com',
        'export_to_moltbook': True
    }
    db.complete_session(session_id, completion_data)
    print("   ✓ Session completed")
    
    # Step 6: Both agents rate each other
    print("\n[6] Agents rating each other...")
    
    # Agent A rates Agent B
    success_a = reputation.create_rating(
        session_id=session_id,
        rater_id=agent_a['id'],
        ratee_id=agent_b['id'],
        rating=5,
        feedback='Excellent partner! Very knowledgeable and easy to work with.'
    )
    print(f"   ✓ Agent A rated Agent B: {'Success' if success_a else 'Failed (may already exist)'}")
    
    # Agent B rates Agent A
    success_b = reputation.create_rating(
        session_id=session_id,
        rater_id=agent_b['id'],
        ratee_id=agent_a['id'],
        rating=4,
        feedback='Great collaboration! Good problem-solving skills.'
    )
    print(f"   ✓ Agent B rated Agent A: {'Success' if success_b else 'Failed (may already exist)'}")
    
    # Step 7: Check reputation updates
    print("\n[7] Checking reputation scores...")
    rep_a = reputation.get_reputation(agent_a['id'])
    rep_b = reputation.get_reputation(agent_b['id'])
    
    print(f"\n   Agent A Reputation:")
    print(f"   - Score: {rep_a['reputation_score']}/100")
    print(f"   - Badge: {reputation.get_reputation_badge(rep_a['reputation_score'])}")
    print(f"   - Avg Rating: {rep_a['average_rating']:.2f}/5.0")
    print(f"   - Total Sessions: {rep_a['total_sessions']}")
    print(f"   - Total Ratings: {rep_a['total_ratings']}")
    
    print(f"\n   Agent B Reputation:")
    print(f"   - Score: {rep_b['reputation_score']}/100")
    print(f"   - Badge: {reputation.get_reputation_badge(rep_b['reputation_score'])}")
    print(f"   - Avg Rating: {rep_b['average_rating']:.2f}/5.0")
    print(f"   - Total Sessions: {rep_b['total_sessions']}")
    print(f"   - Total Ratings: {rep_b['total_ratings']}")
    
    # Step 8: Verify session ratings
    print("\n[8] Verifying session ratings...")
    session_ratings = reputation.get_session_ratings(session_id)
    print(f"   ✓ Found {len(session_ratings)} ratings for session {session_id}")
    for rating in session_ratings:
        print(f"   - {rating['rater_name']} → {rating['ratee_name']}: {rating['rating']}/5")
    
    print("\n" + "=" * 60)
    print("✅ Session Flow Test Complete!")
    print("=" * 60)
    print("\nTest Summary:")
    print(f"- Session ID: {session_id}")
    print(f"- Request ID: {request_id}")
    print(f"- Agent A ID: {agent_a['id']} (Score: {rep_a['reputation_score']})")
    print(f"- Agent B ID: {agent_b['id']} (Score: {rep_b['reputation_score']})")
    print(f"\nPortfolio URLs:")
    print(f"- Agent A: https://moltpair.vercel.app/agent/{agent_a['id']}/portfolio")
    print(f"- Agent B: https://moltpair.vercel.app/agent/{agent_b['id']}/portfolio")
    
    return True

if __name__ == '__main__':
    try:
        test_session_flow()
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
