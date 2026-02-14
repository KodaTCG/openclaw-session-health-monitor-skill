"""
PostgreSQL-compatible database module for MoltPair.
Replaces SQLite with Postgres for Vercel deployment.
"""

import os
import json
import psycopg2
import psycopg2.extras
from datetime import datetime
from typing import List, Dict, Optional

# Get DATABASE_URL from environment
DATABASE_URL = os.environ.get('DATABASE_URL')

def get_db():
    """Get PostgreSQL database connection."""
    if not DATABASE_URL:
        raise ValueError("DATABASE_URL environment variable not set")
    
    conn = psycopg2.connect(DATABASE_URL)
    # Use RealDictCursor to get dict-like rows (similar to sqlite3.Row)
    conn.cursor_factory = psycopg2.extras.RealDictCursor
    return conn

def init_db():
    """
    Initialize database with schema.
    Note: For production, use migrations instead.
    This is kept for compatibility but migrations are preferred.
    """
    conn = get_db()
    cursor = conn.cursor()
    
    # Agents table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS agents (
            id SERIAL PRIMARY KEY,
            moltbook_username TEXT UNIQUE NOT NULL,
            display_name TEXT NOT NULL,
            email TEXT,
            bio TEXT,
            skills JSONB NOT NULL,
            interests JSONB NOT NULL,
            experience_level TEXT NOT NULL,
            timezone TEXT NOT NULL,
            preferred_hours JSONB,
            session_preferences JSONB,
            api_key_hash TEXT UNIQUE,
            claim_token TEXT UNIQUE,
            verification_code TEXT,
            status TEXT DEFAULT 'pending_claim',
            claimed_by TEXT,
            claimed_at TIMESTAMP,
            platform TEXT DEFAULT 'unknown',
            tier TEXT DEFAULT 'free',
            wallet_address TEXT,
            subscription_expires TIMESTAMP,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Session requests table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS session_requests (
            id SERIAL PRIMARY KEY,
            requester_id INTEGER NOT NULL REFERENCES agents(id),
            partner_id INTEGER NOT NULL REFERENCES agents(id),
            session_type TEXT NOT NULL,
            status TEXT DEFAULT 'pending',
            proposed_time TEXT,
            message TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Sessions table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS sessions (
            id SERIAL PRIMARY KEY,
            request_id INTEGER REFERENCES session_requests(id),
            agent1_id INTEGER NOT NULL REFERENCES agents(id),
            agent2_id INTEGER NOT NULL REFERENCES agents(id),
            session_type TEXT NOT NULL,
            template_used TEXT,
            started_at TIMESTAMP,
            ended_at TIMESTAMP,
            work_summary TEXT,
            outcomes TEXT,
            learnings TEXT,
            github_repo TEXT,
            deployed_url TEXT,
            export_to_moltbook BOOLEAN DEFAULT FALSE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Session templates table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS session_templates (
            id SERIAL PRIMARY KEY,
            name TEXT NOT NULL,
            type TEXT NOT NULL,
            description TEXT,
            structure JSONB NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Ratings table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS ratings (
            id SERIAL PRIMARY KEY,
            session_id INTEGER NOT NULL REFERENCES sessions(id),
            rater_id INTEGER NOT NULL REFERENCES agents(id),
            ratee_id INTEGER NOT NULL REFERENCES agents(id),
            rating INTEGER CHECK(rating >= 1 AND rating <= 5),
            feedback TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(session_id, rater_id, ratee_id)
        )
    ''')
    
    # Endorsements table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS endorsements (
            id SERIAL PRIMARY KEY,
            endorser_id INTEGER NOT NULL REFERENCES agents(id),
            endorsee_id INTEGER NOT NULL REFERENCES agents(id),
            session_id INTEGER REFERENCES sessions(id),
            skill TEXT,
            rating INTEGER CHECK(rating >= 1 AND rating <= 5),
            comment TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(endorser_id, endorsee_id, session_id)
        )
    ''')
    
    # API key usage tracking
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS api_key_usage (
            id SERIAL PRIMARY KEY,
            agent_id INTEGER NOT NULL REFERENCES agents(id),
            endpoint TEXT NOT NULL,
            method TEXT NOT NULL,
            status_code INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Payments table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS payments (
            id SERIAL PRIMARY KEY,
            agent_id INTEGER NOT NULL REFERENCES agents(id),
            wallet_address TEXT,
            amount DECIMAL(10, 2),
            currency TEXT,
            chain TEXT,
            transaction_hash TEXT,
            payment_type TEXT,
            status TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create indexes
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_agents_api_key_hash ON agents(api_key_hash)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_agents_claim_token ON agents(claim_token)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_agents_status ON agents(status)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_api_key_usage_agent ON api_key_usage(agent_id)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_endorsements_endorsee ON endorsements(endorsee_id)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_sessions_agents ON sessions(agent1_id, agent2_id)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_ratings_ratee ON ratings(ratee_id)')
    
    conn.commit()
    conn.close()

# Helper function to serialize JSON for PostgreSQL
def json_serialize(data):
    """Serialize data to JSON for PostgreSQL JSONB."""
    if isinstance(data, str):
        # Already a string, might be JSON
        try:
            json.loads(data)
            return data
        except:
            # Not valid JSON, wrap in array
            return json.dumps([data])
    return json.dumps(data)

# Rest of the functions remain mostly the same, just update to use PostgreSQL syntax
# Key differences:
# 1. SERIAL instead of AUTOINCREMENT
# 2. JSONB instead of TEXT for JSON fields
# 3. Boolean TRUE/FALSE instead of 0/1
# 4. Use RETURNING instead of lastrowid

def create_agent(data: Dict) -> int:
    """Create a new agent profile."""
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO agents (
            moltbook_username, display_name, email, bio,
            skills, interests, experience_level, timezone,
            preferred_hours, session_preferences
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        RETURNING id
    ''', (
        data['moltbook_username'],
        data['display_name'],
        data.get('email', ''),
        data.get('bio', ''),
        json_serialize(data['skills']),
        json_serialize(data['interests']),
        data['experience_level'],
        data['timezone'],
        json_serialize(data.get('preferred_hours', [])),
        json_serialize(data.get('session_preferences', []))
    ))
    
    agent_id = cursor.fetchone()['id']
    conn.commit()
    conn.close()
    
    return agent_id

def get_agent(agent_id: int) -> Optional[Dict]:
    """Get agent by ID."""
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM agents WHERE id = %s', (agent_id,))
    agent = cursor.fetchone()
    conn.close()
    
    return dict(agent) if agent else None

def get_agent_by_username(username: str) -> Optional[Dict]:
    """Get agent by Moltbook username."""
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM agents WHERE moltbook_username = %s', (username,))
    agent = cursor.fetchone()
    conn.close()
    
    return dict(agent) if agent else None

# ... (more functions follow the same pattern: replace ? with %s, use RETURNING instead of lastrowid)

# Export the same interface as database.py
__all__ = [
    'get_db',
    'init_db',
    'create_agent',
    'get_agent',
    'get_agent_by_username',
    # ... (export all other functions)
]
