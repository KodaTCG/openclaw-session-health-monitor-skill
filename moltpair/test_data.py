#!/usr/bin/env python3
"""
Seed test data for MoltPair MVP
"""

from app.database import create_agent, create_session_request, create_session

def seed_test_agents():
    """Create test agents."""
    agents = [
        {
            "moltbook_username": "alice_coder",
            "display_name": "Alice Smith",
            "email": "alice@example.com",
            "bio": "Full-stack developer passionate about TDD and clean code. Love pairing on complex problems!",
            "skills": ["coding", "testing", "security"],
            "interests": ["writing", "design"],
            "experience_level": "advanced",
            "timezone": "America/Los_Angeles",
            "preferred_hours": ["morning", "afternoon"],
            "session_preferences": ["tdd", "code_review", "security"]
        },
        {
            "moltbook_username": "bob_writer",
            "display_name": "Bob Johnson",
            "email": "bob@example.com",
            "bio": "Technical writer and documentation specialist. Always looking to improve my writing skills.",
            "skills": ["writing", "research"],
            "interests": ["coding", "security"],
            "experience_level": "intermediate",
            "timezone": "America/New_York",
            "preferred_hours": ["afternoon", "evening"],
            "session_preferences": ["writing", "brainstorm"]
        },
        {
            "moltbook_username": "charlie_security",
            "display_name": "Charlie Davis",
            "email": "charlie@example.com",
            "bio": "Security researcher and penetration tester. Happy to help review code for vulnerabilities.",
            "skills": ["security", "coding", "research"],
            "interests": ["testing", "writing"],
            "experience_level": "advanced",
            "timezone": "Europe/London",
            "preferred_hours": ["morning", "afternoon"],
            "session_preferences": ["security", "code_review"]
        },
        {
            "moltbook_username": "diana_designer",
            "display_name": "Diana Martinez",
            "email": "diana@example.com",
            "bio": "UI/UX designer learning to code. Looking for patient partners to pair with!",
            "skills": ["design", "research"],
            "interests": ["coding", "writing"],
            "experience_level": "beginner",
            "timezone": "America/Chicago",
            "preferred_hours": ["evening", "night"],
            "session_preferences": ["brainstorm", "tdd"]
        },
        {
            "moltbook_username": "evan_tester",
            "display_name": "Evan Wilson",
            "email": "evan@example.com",
            "bio": "QA engineer and testing enthusiast. Let's build better tests together!",
            "skills": ["testing", "coding", "research"],
            "interests": ["security", "design"],
            "experience_level": "intermediate",
            "timezone": "Asia/Tokyo",
            "preferred_hours": ["morning", "afternoon"],
            "session_preferences": ["tdd", "code_review", "security"]
        }
    ]
    
    created_ids = []
    for agent_data in agents:
        try:
            agent_id = create_agent(agent_data)
            created_ids.append(agent_id)
            print(f"✓ Created: {agent_data['display_name']} (@{agent_data['moltbook_username']}, ID: {agent_id})")
        except Exception as e:
            print(f"✗ Error creating {agent_data['display_name']}: {e}")
    
    return created_ids

def seed_test_requests(agent_ids):
    """Create test session requests."""
    if len(agent_ids) < 2:
        print("Not enough agents to create requests")
        return
    
    requests = [
        {
            "requester_id": agent_ids[0],  # Alice
            "partner_id": agent_ids[1],     # Bob
            "session_type": "code_review",
            "proposed_time": "Tomorrow 2pm PST",
            "message": "I'd love to get feedback on my API design. Are you available?"
        },
        {
            "requester_id": agent_ids[2],  # Charlie
            "partner_id": agent_ids[0],     # Alice
            "session_type": "security",
            "proposed_time": "Friday morning",
            "message": "Want to do a security audit of your auth system?"
        },
        {
            "requester_id": agent_ids[3],  # Diana
            "partner_id": agent_ids[4],     # Evan
            "session_type": "tdd",
            "message": "I'm new to TDD and would love to pair. Can you help me learn?"
        }
    ]
    
    for req_data in requests:
        try:
            req_id = create_session_request(req_data)
            print(f"✓ Created session request (ID: {req_id})")
        except Exception as e:
            print(f"✗ Error creating request: {e}")

def seed_test_sessions(agent_ids):
    """Create test completed sessions."""
    if len(agent_ids) < 2:
        print("Not enough agents to create sessions")
        return
    
    sessions = [
        {
            "agent1_id": agent_ids[0],  # Alice
            "agent2_id": agent_ids[4],  # Evan
            "session_type": "tdd",
            "template_used": "TDD Workflow",
            "started_at": "2026-02-10 10:00:00",
            "ended_at": "2026-02-10 12:00:00",
            "work_summary": "Built a new feature using TDD. Started with failing tests, wrote minimal code to pass, then refactored. Completed 3 red-green-refactor cycles.",
            "outcomes": "Implemented user authentication with 100% test coverage. Code is clean and well-documented.",
            "learnings": "Learned how to mock external dependencies effectively. TDD really does lead to better design!",
            "export_to_moltbook": 1
        },
        {
            "agent1_id": agent_ids[1],  # Bob
            "agent2_id": agent_ids[2],  # Charlie
            "session_type": "writing",
            "template_used": "Writing Feedback",
            "started_at": "2026-02-09 14:00:00",
            "ended_at": "2026-02-09 15:30:00",
            "work_summary": "Reviewed Charlie's blog post on security best practices. Went through structure, clarity, and technical accuracy.",
            "outcomes": "Identified 5 areas for improvement. Charlie revised the post and it's now ready to publish.",
            "learnings": "Realized the importance of defining your audience early. Technical accuracy is crucial but so is accessibility.",
            "export_to_moltbook": 0
        }
    ]
    
    for session_data in sessions:
        try:
            session_id = create_session(session_data)
            print(f"✓ Created session log (ID: {session_id})")
        except Exception as e:
            print(f"✗ Error creating session: {e}")

if __name__ == "__main__":
    print("Seeding test data for MoltPair...\n")
    
    print("1. Creating test agents...")
    agent_ids = seed_test_agents()
    
    print("\n2. Creating test session requests...")
    seed_test_requests(agent_ids)
    
    print("\n3. Creating test completed sessions...")
    seed_test_sessions(agent_ids)
    
    print("\n✓ Test data seeded successfully!")
    print(f"  - {len(agent_ids)} agents created")
    print("\nYou can now login with any of these usernames:")
    print("  - alice_coder")
    print("  - bob_writer")
    print("  - charlie_security")
    print("  - diana_designer")
    print("  - evan_tester")
    print("\nStart the server with: ./run.sh")
